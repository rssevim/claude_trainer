"""Module 05 — Minimal, working implementations of the five workflow patterns.

Usage: python patterns.py [chain|route|parallel|orchestrator|evaluator]
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Literal

import anthropic
from pydantic import BaseModel

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()


def llm(prompt: str, system: str = "", effort: str = "medium") -> str:
    """The simplest form of the augmented LLM: a single call that returns text."""
    params = dict(model=MODEL, max_tokens=8000, output_config={"effort": effort},
                  messages=[{"role": "user", "content": prompt}])
    if system:
        params["system"] = system
    r = client.messages.create(**params)
    return "".join(b.text for b in r.content if b.type == "text")


def structured(prompt: str, schema: type[BaseModel], effort: str = "low") -> BaseModel:
    r = client.messages.parse(model=MODEL, max_tokens=4000, output_format=schema,
                              output_config={"effort": effort},
                              messages=[{"role": "user", "content": prompt}])
    return r.parsed_output


# 1) CHAINING ------------------------------------------------------------
def chain() -> None:
    product = "Solar-powered, foldable camping lantern; 3 light modes; USB-C charging; IPX6 waterproof."
    draft = llm(f"Write a 150-word promotional text for this product:\n{product}")
    # Programmatic gate: check in code
    words = len(draft.split())
    print(f"[gate] draft has {words} words")
    if words > 120:
        draft = llm(f"Cut this text down to 100 words while preserving its meaning:\n<text>{draft}</text>")
    spanish = llm(f"Translate this marketing text into natural Spanish:\n<text>{draft}</text>")
    print("EN:\n", draft, "\n\nES:\n", spanish)


# 2) ROUTING -----------------------------------------------------------
class Route(BaseModel):
    category: Literal["refund", "technical", "general", "unsure"]


ROUTE_SYSTEM = {
    "refund": "You are a refunds specialist. Refund policy: 14 days, with the invoice. List the steps as a numbered list.",
    "technical": "You are a senior support engineer. Ask diagnostic questions first, then propose a fix.",
    "general": "You are a friendly customer representative. Keep it short.",
    "unsure": "You are a customer representative. Ask a single question to clarify the request.",
}


def route() -> None:
    for question in ["The shoes I bought are too small, I want to send them back.",
                     "The app gets stuck on a white screen when it opens.",
                     "Is your store open on Sundays?"]:
        r = structured(f"Classify the customer message:\n<message>{question}</message>", Route)
        answer = llm(question, system=ROUTE_SYSTEM[r.category], effort="low")
        print(f"\n[{r.category}] {question}\n→ {answer[:300]}")


# 3) PARALLELIZATION (sectioning + voting) -----------------------------
CODE = '''
def get_user(id):
    query = "SELECT * FROM users WHERE id = " + id
    return db.execute(query).fetchall()[0]
'''


def parallel() -> None:
    perspectives = {
        "security": "Focus only on security vulnerabilities.",
        "performance": "Focus only on performance problems.",
        "readability": "Focus only on readability and naming.",
    }
    with ThreadPoolExecutor() as pool:  # sectioning: independent jobs at the same time
        results = dict(zip(perspectives, pool.map(
            lambda s: llm(f"Review this code. {s} At most 3 bullet points.\n```python{CODE}```", effort="low"),
            perspectives.values())))
    for name, s in results.items():
        print(f"\n## {name}\n{s}")

    class Vote(BaseModel):
        has_sql_injection: bool

    with ThreadPoolExecutor() as pool:  # voting: the same question 3 times, majority decision
        votes = list(pool.map(lambda _: structured(f"Does this code have SQL injection?\n{CODE}", Vote).has_sql_injection,
                              range(3)))
    print(f"\nVotes: {votes} → decision: {sum(votes) >= 2}")


# 4) ORCHESTRATOR-WORKERS ----------------------------------------------------
class Plan(BaseModel):
    subtasks: list[str]


def orchestrator() -> None:
    goal = "Prepare an Instagram launch campaign for a small café."
    plan = structured(f"Split this goal into 3-5 subtasks that can be carried out independently. Each subtask is one sentence.\n{goal}",
                      Plan, effort="medium")
    print("Plan:", *plan.subtasks, sep="\n - ")
    with ThreadPoolExecutor() as pool:
        outputs = list(pool.map(lambda t: llm(f"Overall goal: {goal}\nYour subtask: {t}\nBe short and concrete.",
                                              effort="low"), plan.subtasks))
    combined = "\n\n".join(f"<subtask name='{t}'>\n{o}\n</subtask>" for t, o in zip(plan.subtasks, outputs))
    print("\n=== SYNTHESIS ===\n", llm(f"Merge these pieces into a single coherent campaign plan:\n{combined}"))


# 5) EVALUATOR-OPTIMIZER -------------------------------------------
class Evaluation(BaseModel):
    score: int  # 1-10
    passed: bool
    feedback: str


def evaluator() -> None:
    task = "An internal email at a software company on 'Why a culture of written tests?' (at most 120 words)."
    criteria = "One clear message; a concrete example; a call to action; no more than 120 words; professional but warm tone."
    draft = llm(task)
    for rnd in range(1, 4):  # an upper bound that prevents endless refinement
        e = structured(f"Criteria: {criteria}\n<draft>{draft}</draft>\n"
                       f"Score 1-10 against the criteria; if 8 or above, passed=true.", Evaluation, effort="medium")
        print(f"[round {rnd}] score={e.score} passed={e.passed} → {e.feedback[:150]}")
        if e.passed:
            break
        draft = llm(f"{task}\nPrevious draft:\n<draft>{draft}</draft>\n"
                    f"Evaluator feedback:\n{e.feedback}\nRewrite it based on the feedback.")
    print("\nFINAL VERSION:\n", draft)


if __name__ == "__main__":
    patterns = {f.__name__: f for f in [chain, route, parallel, orchestrator, evaluator]}
    choice = sys.argv[1] if len(sys.argv) > 1 else ""
    if choice not in patterns:
        raise SystemExit(f"Usage: python patterns.py [{'|'.join(patterns)}]")
    patterns[choice]()
