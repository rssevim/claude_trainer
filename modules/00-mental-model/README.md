# Module 00 — Mental Model: LLMs, Tokens, Context and What "Agentic" Means

> **Level:** 🟢 Beginner · **Time:** ~2 hours · **Prerequisite:** Basic Python

## 🎯 Learning objectives

By the end of this module:
- You'll be able to roughly explain how an LLM (Claude) processes a request.
- You'll distinguish between tokens, the context window, `max_tokens`, and effort.
- You'll know the Claude model family (Fable / Opus / Sonnet / Haiku) and when to choose which.
- You'll learn the precise meaning of words like "agent", "workflow", "harness", "tool", "skill" in this guide.

---

## 🧠 1. Concept

### 1.1 An LLM is a "next-token predictor" — but not only that

Claude generates the continuation of the text it is given (the context), token by token. A **token** is a chunk of text smaller than a word (in English a word is often 1-2 tokens; in agglutinative languages like Turkish, often 2-4). Important consequences:

- Claude **has no memory**. On every API call you resend the whole conversation (system instruction + messages + tool results). Everything we call "memory" is really *what we put into the context*.
- Claude **only knows what it sees in the context** (+ general knowledge from its training data). If you want it to know something about your project, you have to put it in the context.
- Output is **probabilistic**. The same input may not produce the same output every time; that's why measurement (evals) is essential.

### 1.2 Context window = your work desk

```
┌──────────────────────── Context window (Opus 5.5: 1M tokens) ────────────────────────┐
│ [tool definitions] [system prompt] [msg 1] [msg 2] [tool result] ... [last message]  │ → [Claude's answer]
└──────────────────────────────────────────────────────────────────────────────────────┘
```

- **A big desk ≠ a messy desk.** That 1M tokens fit doesn't mean putting 1M tokens in is a good idea. Irrelevant information distracts and increases cost and latency. This is called **context rot**. All of Module 06 is about it.
- **`max_tokens`**: the maximum number of tokens the answer can have. If exceeded, the answer is cut off and `stop_reason == "max_tokens"`.

### 1.3 Thinking and effort

Newer Claude models can "think" before answering (**adaptive thinking**): they decide for themselves how much to think depending on the question. You steer this with **`effort`**: `low` → `medium` → `high` → `xhigh` → `max`. Higher effort = deeper thinking, more tokens, slower, usually better results (especially for coding and agentic work).

### 1.4 The model family (December 2026)

| Model | ID | When? | Price (per 1M tokens, input/output) |
|---|---|---|---|
| Claude Fable 5.2 | `claude-fable-5-2` | The hardest, longest-running reasoning and agentic work | $8 / $40 |
| **Claude Opus 5.5** | `claude-opus-5-5` | **Default.** Hard coding, agents, complex analysis | $4 / $20 |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Everyday coding and agent work, speed/quality balance | $2 / $10 |
| Claude Haiku 5.5 | `claude-haiku-5-5` | High volume, low latency: classification, sub-agent workers | $0.10 / $0.50 |

> ⚠️ **Don't memorize model IDs — verify them.** For the current list, call `client.models.list()` or check the docs. Never add a date suffix to a model ID yourself.

**Model selection rule:** Start with the most capable model, run the task, measure with an eval. Then try moving to a cheaper model or lower effort *while measuring*. Starting with "a cheap model is probably enough" leads to blaming bad results on the prompt and wasting time.

### 1.5 This guide's vocabulary (the 10 most important concepts)

| Concept | Meaning in this guide |
|---|---|
| **Prompt** | The instruction + context given to the model. |
| **Tool** | A function Claude can *ask* to call, which you (or a server) execute. |
| **Workflow** | A system where LLM calls and tools are combined along paths **predefined in code**. |
| **Agent** | A system where the LLM **decides its own steps**, progressing toward a goal by using tools in a loop. |
| **Agent loop** | The "call the model → did it ask for a tool? → run it → return the result → repeat" cycle. |
| **Harness** | Everything that wraps the model: loop, tools, permissions, context management, state, logging, budget. Claude Code is a harness. |
| **Context engineering** | The discipline of putting the *right* information, in the *right amount*, into the context at every step. |
| **Skill** | A package of instructions + scripts + resources loaded when needed (`SKILL.md`). |
| **Subagent** | A helper agent that runs with its own clean context and returns its result to the main agent as a summary. |
| **MCP** | Model Context Protocol: an open protocol that connects tools and data to agents in a standard way. |

Full glossary: [resources/glossary.md](../../resources/glossary.md)

---

## 📍 2. When do you need "agentic"?

The main idea in Anthropic's writing on agents: **start with the simplest solution, and add complexity only when it brings measurable benefit.**

Ask four questions before building an agent:

1. **Complexity:** Is the task multi-step and impossible to fully specify in advance? ("Turn this design doc into a PR" ✅ / "Extract the title from this PDF" ❌)
2. **Value:** Is the result worth the higher cost and latency?
3. **Feasibility:** Is Claude good enough at this kind of work? (Test it with a small trial.)
4. **Cost of errors:** Can mistakes be caught and undone? (tests, review, rollback)

If the answer to any of them is "no", stay at a simpler level.

---

## ⚖️ 3. Common mental-model mistakes

| Wrong belief | The truth |
|---|---|
| "Claude remembers our previous conversation." | The API is stateless; you send the history. |
| "Longer prompt = better result." | More *relevant* prompt = better result. |
| "The model got it wrong, let me write 'NEVER' in ALL CAPS in the prompt." | New models are very sensitive to instructions; shouting causes overreaction. Explain the reason. |
| "An agent solves everything." | Most jobs are solved cheaper, faster and more reliably with a single call or a simple workflow. |
| "The code in that old blog post will work." | The API changes fast (e.g. `budget_tokens`, `temperature`, prefill, forced `tool_choice` return a 400 error on new models). |

---

## 🪜 4. Step by step: your first contact

1. Do the setup (main [README](../../README.md#️-setup-10-minutes)).
2. Run `python modules/02-claude-api/examples/01_first_request.py`.
3. Look at the `usage` field in the output: `input_tokens`, `output_tokens`. Compute the cost: `input × 4/1e6 + output × 20/1e6` dollars.
4. ⚠️ **Watch out:** Never write the API key into code, never commit it. The `.env` file is in `.gitignore`.

---

## 🏋️ 5. Exercises

**🟢 E1 — Token intuition.** Count the same paragraph in English and in another language (e.g. Turkish) with `client.messages.count_tokens(...)`. Which one has more tokens? Why?

<details><summary>Hint / solution</summary>

```python
import anthropic
client = anthropic.Anthropic()
for text in ["AI agents use tools in a loop.",
             "Yapay zekâ ajanları araçları döngü içinde kullanır."]:
    r = client.messages.count_tokens(model="claude-opus-5-5",
                                     messages=[{"role": "user", "content": text}])
    print(r.input_tokens, text)
```
Because Turkish is an agglutinative language, words get split into more pieces; the same meaning usually takes more tokens than in English. Takeaway: for non-English applications, budget a bit more for cost and context than you would for English.
</details>

**🟡 E2 — Decision exercise.** Classify the following as "single call / workflow / agent" and write your reasoning:
(a) Sorting a customer email into one of 5 categories, (b) Producing a blog post through draft→edit→SEO title steps, (c) Reading a GitHub issue, fixing the code and getting the tests to pass, (d) Translating 10,000 product descriptions.

<details><summary>Solution</summary>

(a) Single call (+ structured output). (b) Workflow: prompt chaining, the steps are fixed. (c) Agent: which files to look at and which tests will break can't be known in advance. (d) Single call × 10,000 → **Batch API** (50% cheaper, asynchronous). An agent is unnecessary.
</details>

**🔴 E3 — Cost model.** An agent resends the whole history on every turn. Compute the total input tokens of a 20-turn session where 3,000 tokens are added to the context each turn. Then explain why prompt caching (cache-read price is ~5% of normal) matters so much.

<details><summary>Solution</summary>

Input on turn *n* ≈ 3,000 × n. Total = 3,000 × (1+2+…+20) = 3,000 × 210 = **630,000 tokens**. While the context grows to 60,000, the total cost grows quadratically. With caching, the previous prefix is read from the cache on each turn; only the new 3,000 tokens pay full price. For agents, caching isn't an "optional optimization" — it's a fundamental architectural decision (Modules 02 and 06).
</details>

---

## ✅ 6. Test yourself

1. Why does Claude seem to "remember" the conversation from a previous API call?
2. What's the difference between `max_tokens` and the context window?
3. What's the fundamental difference between a workflow and an agent?
4. Name three example responsibilities of a harness.

<details><summary>Answers</summary>

1. Because the application (or Claude Code) resends the whole history on every call.
2. The context window is the total number of tokens the model can see at once; `max_tokens` is the maximum length of the answer.
3. In a workflow, code determines the path; in an agent, the model decides its own steps.
4. Running the loop, executing tools, checking permissions, managing context, logging, limiting the budget.
</details>

---

## 📌 Summary

- An LLM is stateless; context = memory. What you put in the context is everything.
- Model selection: start strong, move down while measuring.
- The simplicity principle: single call → workflow → agent.
- Agent = model + tools + loop; harness = the engineering that wraps all of it.

➡️ Next: [Module 01 — Prompt Engineering](../01-prompt-engineering/)
