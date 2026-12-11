"""Module 17 — A reusable loop controller with honest exits.

    produce → check → (classify failure) → correct → repeat
    Exits:
      SUCCESS  the check passes (evidence, not the model's opinion)
      BUDGET   max iterations / tokens reached
      STALL    the distance to the goal didn't shrink for STALL_ROUNDS rounds,
               or the exact same failure repeated
    After every iteration the controller writes STATE.md, so a crash or a new session resumes
    instead of starting over.

Demo: Claude fixes a small buggy module until pytest is green.
Usage:
    python loop_controller.py            # live demo (API calls)
    python loop_controller.py --dry-run  # simulated runs showing each exit, no API calls
"""
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

MAX_ITERATIONS = 6
MAX_TOKENS_TOTAL = 200_000
STALL_ROUNDS = 2          # no improvement for this many consecutive rounds -> stop


@dataclass
class CheckResult:
    passed: bool
    distance: int          # how far from the goal, e.g. number of failing tests (0 = done)
    failure: str = ""      # short failure signature


@dataclass
class LoopState:
    goal: str
    iteration: int = 0
    tokens: int = 0
    history: list[str] = field(default_factory=list)   # one line per iteration
    distances: list[int] = field(default_factory=list)

    def write(self, path: Path, exit_reason: str = "running") -> None:
        path.write_text(
            f"# STATE\nGoal: {self.goal}\nStatus: {exit_reason}\nIteration: {self.iteration}\n"
            f"Tokens used: {self.tokens}\nDistance per round: {self.distances}\n\n## History\n"
            + "\n".join(f"- {h}" for h in self.history)
            + "\n\n## Next action\n"
            + ("none (done)" if exit_reason == "SUCCESS" else "human: read the history and change the plan, check or model")
            + "\n"
        )


def classify(failure: str) -> str:
    """Different failures need different responses (Module 17, section 2.5)."""
    f = failure.lower()
    if "timeout" in f or "overloaded" in f:
        return "transient: retry with backoff"
    if "permission" in f or "denied" in f:
        return "permission: ask a human"
    if "modulenotfound" in f or "importerror" in f:
        return "environment: fix setup, not code"
    return "test failure: change the code, never the test"


def run_loop(goal: str, step: Callable[[str], tuple[str, int]], check: Callable[[], CheckResult],
             state_file: Path) -> str:
    state = LoopState(goal=goal)
    feedback = ""
    last_failure = None
    while True:
        state.iteration += 1
        if state.iteration > MAX_ITERATIONS or state.tokens > MAX_TOKENS_TOTAL:
            state.write(state_file, "BUDGET")
            return "BUDGET"

        note, used = step(feedback)
        state.tokens += used
        res = check()
        state.distances.append(res.distance)
        state.history.append(f"it{state.iteration}: {note} -> distance={res.distance} {res.failure[:80]}")

        if res.passed:
            state.write(state_file, "SUCCESS")
            return "SUCCESS"

        # Stall exit 1: the exact same failure twice in a row
        if res.failure and res.failure == last_failure:
            state.write(state_file, "STALL (same failure twice)")
            return "STALL"
        last_failure = res.failure

        # Stall exit 2: the distance didn't shrink for STALL_ROUNDS consecutive rounds
        d = state.distances
        if len(d) > STALL_ROUNDS and all(d[-i] >= d[-i - 1] for i in range(1, STALL_ROUNDS + 1)):
            state.write(state_file, f"STALL (no progress in {STALL_ROUNDS} rounds)")
            return "STALL"

        feedback = f"[{classify(res.failure)}] {res.failure}"
        state.write(state_file)


# --------------------------------------------------------------------------- dry run
def dry_run() -> None:
    scenarios = {
        "converges": [3, 2, 0],
        "stalls": [5, 3, 3, 3],
        "spins on the same error": ["E", "E"],
        "never finishes": [9, 8, 7, 6, 5, 4, 3],
    }
    tmp = Path(tempfile.mkdtemp(prefix="m17-dry-"))
    for name, seq in scenarios.items():
        it = iter(seq)
        current = {"v": None}

        def step(feedback, it=it, current=current):
            current["v"] = next(it, current["v"])
            return f"simulated attempt (feedback: {feedback[:40] or '-'})", 1000

        def check(current=current):
            v = current["v"]
            if v == "E":
                return CheckResult(False, 1, "AssertionError: expected 302, got 200")
            return CheckResult(v == 0, v, "" if v == 0 else f"{v} failing tests (round value {v})")

        result = run_loop(f"demo: {name}", step, check, tmp / f"STATE-{name.replace(' ', '_')}.md")
        print(f"{name:28s} -> {result}")
    print(f"\nState files: {tmp}")


# --------------------------------------------------------------------------- live demo
BUGGY = '''\
def mean(xs):
    return sum(xs) / len(xs) + 1

def median(xs):
    s = sorted(xs)
    return s[len(s) // 2]

def word_count(text):
    return len(text.split(" "))
'''

TESTS = '''\
import pytest
from stats import mean, median, word_count

def test_mean(): assert mean([1, 2, 3]) == 2
def test_mean_empty():
    with pytest.raises(ValueError): mean([])
def test_median_odd(): assert median([3, 1, 2]) == 2
def test_median_even(): assert median([4, 1, 3, 2]) == 2.5
def test_word_count(): assert word_count("  hello   world ") == 2
'''


def live() -> None:
    import anthropic
    from pydantic import BaseModel

    model = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
    client = anthropic.Anthropic()
    work = Path(tempfile.mkdtemp(prefix="m17-"))
    (work / "stats.py").write_text(BUGGY)
    (work / "test_stats.py").write_text(TESTS)

    class Fix(BaseModel):
        what_changed: str
        file_content: str

    def step(feedback: str) -> tuple[str, int]:
        prompt = (f"<goal>All tests in test_stats.py pass. Only stats.py may change; never the tests.</goal>\n"
                  f"<stats.py>\n{(work / 'stats.py').read_text()}\n</stats.py>\n"
                  f"<tests>\n{TESTS}\n</tests>\n<last_check>\n{feedback or 'not run yet'}\n</last_check>\n"
                  "Return the complete new stats.py and one line on what you changed.")
        r = client.messages.parse(model=model, max_tokens=4000, output_format=Fix,
                                  output_config={"effort": "low"},
                                  messages=[{"role": "user", "content": prompt}])
        (work / "stats.py").write_text(r.parsed_output.file_content)
        return r.parsed_output.what_changed, r.usage.input_tokens + r.usage.output_tokens

    def check() -> CheckResult:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                           cwd=work, capture_output=True, text=True, timeout=120)
        out = p.stdout + p.stderr
        m = re.search(r"(\d+) failed", out)
        failing = int(m.group(1)) if m else (0 if p.returncode == 0 else 1)
        first_fail = next((l for l in out.splitlines() if l.startswith("FAILED")), "")
        return CheckResult(p.returncode == 0, failing, first_fail)

    result = run_loop("all tests in test_stats.py pass", step, check, work / "STATE.md")
    print((work / "STATE.md").read_text())
    print(f"Exit: {result}  (workspace: {work})")


if __name__ == "__main__":
    dry_run() if "--dry-run" in sys.argv else live()
