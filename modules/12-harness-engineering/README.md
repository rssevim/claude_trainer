# Module 12 — Harness Engineering

> **Level:** 🔴 Expert · **Time:** ~8 hours · **Prerequisite:** Modules 04, 06, 07-11

## 🎯 Learning objectives
- Define a "harness" and explain its 7 responsibilities together with the design decisions behind them.
- Write your own mini harness (permissions, hooks, trace, budget, context management).
- Choose correctly between the **off-the-shelf harness** options (Tool Runner, Agent SDK, Managed Agents, Claude Code).
- Apply harness patterns for long-running agents (spanning hours/sessions).
- Recognize and clean up harness "cruft" written for older models.

---

## 🧠 1. Concept: The model is the engine, the harness is the car

The same model performs **very differently** with different harnesses. What determines agent quality, alongside the model, is the system wrapped around it: which tools it sees, what goes into its context, when it stops, what's permitted, what happens on errors.

> **Harness = everything that turns a model into an agent.**

### 1.1 The 7 responsibilities of a harness

| # | Responsibility | Key design questions | Equivalent in Claude Code |
|---|---|---|---|
| 1 | **Loop** | When does it stop? How are `pause_turn`/`max_tokens`/`refusal` handled? | Agent loop |
| 2 | **Tools** | Which tools? General (bash) or specific? Descriptions? Output size? | Read/Edit/Bash/Grep... + MCP |
| 3 | **Permissions** | Which actions are automatic, which need approval, which are forbidden? Who approves? | Permission modes + rules + sandbox |
| 4 | **Extension points** | Where do deterministic rules plug in? | Hooks |
| 5 | **Context management** | What's loaded, and when? When is it compacted? Memory? | CLAUDE.md, skills, compaction, subagents |
| 6 | **Observability** | Can every step be traced? Can it be debugged? | Transcripts, `/context`, OpenTelemetry |
| 7 | **Budget and safety net** | Turn, token, money, time limits? Rollback? | Max turns, checkpoints, `max_budget_usd` |

### 1.2 Harness options: build or buy?

| # | Option | You write | Harness | Infrastructure | When |
|---|---|---|---|---|---|
| 1 | **Manual loop** (Messages API) | The whole loop | You | You | Full control, human approval, custom logging, if you don't want a beta dependency |
| 2 | **Tool Runner** (SDK beta) | Only the tool functions | SDK (only the loop) | You | In your own app, with your own tools, with little code |
| 3 | **Claude Agent SDK** | Prompt + options | Claude Code's harness (built-in tools, hooks, subagents, permissions, sessions) | You | A "batteries included" agent working on a file system/code |
| 4 | **Managed Agents** (beta) | Agent configuration | Anthropic | **Anthropic** (a per-session sandbox) | Long-running, versioned agents where you don't want to deal with hosting/sandboxing; scheduled tasks |
| — | **Claude Code (CLI)** | CLAUDE.md, skills, hooks, ... | Ready-made | Your machine/CI | Getting your own work done as a developer |

> Managed Agents gets its own hands-on module: [Module 18](../18-managed-agents/).

**Decision principle:** The less code you own, the less maintenance. But don't put an abstraction you don't understand underneath into production — that's why we first write it by hand in Module 04 and in the mini harness below.

### 1.3 The harness decision in tool design: general or specific?

- **General tools** (bash, file editing, code execution): The most flexible option when the model is very capable; this is where Claude Code's power comes from. Risk: broad privileges → a sandbox is a must.
- **Specific tools** (`refund_order`): Safer, auditable, easy to grant permission for; but less flexible.
- **Hybrid:** General tools + specific, approval-gated tools for critical actions.
- **Programmatic tool calling / code execution:** Instead of calling tools one at a time, the model writes a script that calls them; intermediate results don't enter the context → serious token savings on large data jobs.
- **Tool search:** If there are hundreds of tools, load the definitions on demand instead of up front.

### 1.4 Harness patterns for long-running agents

If a task doesn't fit in a single context window (e.g. writing an entire application), the agent starts every new session "without memory". The patterns Anthropic recommends for long-running agents:

1. **Initializer session:** The first session sets up the environment: a feature list (`features.json` — each one in a "failing" state), a progress file (`PROGRESS.md`), a startup script (`init.sh`), the first git commit.
2. **Coding sessions:** Each session: (a) read the progress file and the git log, (b) run the basic tests to verify everything still works, (c) pick **a single** feature, (d) implement it and verify it end to end, (e) mark the feature as "passing", commit, write a progress note.
3. **Leave it in a clean state:** Every session should end in a committed, working state from which the next one can start smoothly.
4. **Preventing premature "done":** A structured feature list (JSON, which can't easily be overwritten with "all done") + real verification (browser automation, tests).

**Reference implementations to read:** [cwc-long-running-agents](https://github.com/anthropics/cwc-long-running-agents) packs these ideas into three drop-in primitives for Claude Code (and their Agent SDK equivalents):

| Primitive | How it's enforced |
|---|---|
| **Default-FAIL contract**: every row in `test-results.json` starts `"passes": false` | A `PreToolUse` hook denies writes to the results file unless the agent has first *read* an evidence file (screenshot, log) |
| **Fresh-context evaluator**: a subagent with no Write/Edit tools grades the diff | You (or a Stop hook / wrapper script) invoke it; anything but `PASS` sends the builder back |
| **Agent-maintained handoff**: one feature per session, `PROGRESS.md`, commit on stop | `CLAUDE.md` convention + a `Stop` hook that commits as a backstop |

[claude-quickstarts/autonomous-coding](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding) is a minimal two-agent (initializer + coder) harness on the Agent SDK. The cookbook's [Hosting the agent](https://github.com/anthropics/claude-cookbooks/blob/main/claude_agent_sdk/07_Hosting_the_agent.ipynb) notebook covers running an SDK agent as a service.

### 1.5 Harness cruft: code written for older models

As models improve, harness code added to cover the weaknesses of older models starts **doing harm**:

| Cruft | Why it was added | The problem today |
|---|---|---|
| Very low turn limits (e.g. 10) | Models got lost in the loop | New models can finish long tasks; the limit cuts work off midway |
| "Remember: do X" reminders every turn | Instructions got forgotten | New models are very sensitive to instructions; repetition leads to overreaction and broken caches |
| ALL-CAPS "NEVER/ALWAYS" | The model skipped the instruction | Overtriggering |
| `budget_tokens`, `temperature`, prefill, forced `tool_choice` | Old API patterns | 400 errors on new models |
| Aggressive context trimming | Small context windows | Throws away needed information; unnecessary with a 1M context |

> 🔧 The `harness-audit` subcommand of the Claude API skill is designed to audit this kind of cruft systematically. Rule: **Re-validate your harness with evals on every model upgrade** and tear down scaffolding that's no longer needed.

### 1.6 Harness decay check and rules that become infrastructure

> "Every component in a harness encodes an assumption about what the model can't do on its own, and those assumptions are worth stress testing." — Prithvi Rajasekaran (Anthropic). The harness doesn't shrink as models improve; it **moves**.

```
DECAY CHECK (on every model upgrade)
for each component:
    what weakness was this added for?
    remove it on a branch, run the evals (Module 14)
    same or better -> delete it
    worse          -> keep it, write down why
```

The opposite direction matters as much: when the agent makes the same mistake twice, don't just fix the output — fix the **class** of failure by pushing the lesson one step down this ladder:

`explain it in chat → write it in CLAUDE.md/a skill → automate the check (lint rule, test) → enforce it (hook, deny rule, branch protection)`

A good test for your CLAUDE.md/AGENTS.md: every line should trace back to something that actually went wrong. Keep the root file a **map, not a manual** (~40 lines pointing to deeper docs), and keep decisions in a state file outside the conversation (`STATE.md` — template in Module 17).

> 📊 Public evidence that the harness matters as much as the model: LangChain moved its coding agent from 52.8% to 66.5% on Terminal-Bench 2.0 by changing only prompts, tools and middleware; an "agentic harness engineering" paper had an agent iteratively edit another agent's harness and beat the human-designed one — with the gains coming from tools, middleware and memory, **not** the system prompt.

### 1.7 Two API rules every hand-written harness must respect

1. **Keep history append-only.** On current models every thinking block's signature records the conversation prefix that produced it (`system`, the tool set, every earlier message). If your harness edits or reorders earlier turns, later thinking blocks no longer match and the request can fail with a 400. Fable 5.2 enforces this check for every account. Appending new messages (including mid-conversation `system` messages), server-side compaction and context editing are all safe, and an append-only history also keeps the prompt cache warm. Thinking blocks are only readable in the account that produced them.
2. **Give the loop a token budget the model can see.** `output_config={"task_budget": {"type": "tokens", "total": 64000}}` (beta `task-budgets-2026-03-13`) makes the model pace itself and wrap up gracefully instead of being cut off by `max_tokens`. It complements, not replaces, your own `max_turns`/cost cap.

---

## 📍 2. When do you write your own harness?

- An agent embedded inside your product, working with **tools specific to your domain** (e.g. a customer support agent: CRM tools, a refund tool with approval).
- Custom approval flows, audit requirements, custom data policies.
- For coding/file-system-heavy work, on the other hand, **don't write it from scratch**: use the Agent SDK or Managed Agents.

## ⚖️ 3. Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| No trace | "The agent sometimes talks nonsense" but nobody knows why | Write every turn and tool call to JSONL, and read it |
| Permissions left to the model's "good intentions" | The prompt says "don't delete" but a delete tool exists | Restrict authority at the tool level; approval; sandbox |
| No budget | An agent spinning all night, a surprise bill | Turn/token/time/money limits |
| The tool list in a different order every turn | Zero cache hits | Deterministic ordering |
| Trying to solve everything in the harness | A 2,000-line rule engine | First give the model good tools and good context; add scaffolding while measuring |
| Writing the harness once and forgetting it | Performance drops on a new model | Evals + cruft cleanup on model upgrades |

---

## 🪜 4. Step by step: a harness design checklist

1. **Write down the task and the definition of "done".** How will verification happen? (tests, a schema, a human)
2. **Is an off-the-shelf harness enough?** (Agent SDK / Managed Agents) If yes, start there.
3. **Tool inventory:** For each tool, a permission level (automatic/approval/forbidden), an output limit, an error message format.
4. **Security boundary:** Where does the agent run? How are file system and network access restricted? (container, sandbox, read-only connections)
5. **Context plan:** What's loaded up front, what on demand? Compaction threshold? Memory file?
6. **Observability:** Trace format; which metrics (turns, tokens, cache hit rate, tool error rate, time, cost)?
7. **Budget:** Turns, tokens, money, time. When a limit is exceeded, finish *with a status report*.
8. **Eval:** Measure the success rate on at least 10-20 realistic tasks (Module 14). Re-measure after every harness change.
9. ⚠️ **Read real traces.** Don't "optimize" without reading the traces of the first 20 runs line by line.

---

## 💻 5. Examples

| File | Content |
|---|---|
| [`examples/mini_harness.py`](examples/mini_harness.py) | A ~250-line harness covering all 7 responsibilities: a tool registration decorator, permission levels, pre/post hooks, a JSONL trace, threshold-based masking, a budget |
| [`examples/agent_sdk_example.py`](examples/agent_sdk_example.py) | The same ideas with the Claude Agent SDK: a custom tool (in-process MCP), a PreToolUse hook, a sub-agent, `max_turns`, `max_budget_usd` |
| [`examples/trace_analysis.py`](examples/trace_analysis.py) | An analysis script that summarizes the mini harness's JSONL trace |

```bash
python modules/12-harness-engineering/examples/mini_harness.py
python modules/12-harness-engineering/examples/trace_analysis.py modules/12-harness-engineering/examples/workspace/.trace-*.jsonl
```

---

## 🏋️ 6. Exercises

**🟢 E1 — Trace analysis.** Run `mini_harness.py`, then summarize the trace with `trace_analysis.py`. What's the cache hit rate? Which tool takes the most time?

**🟡 E2 — Rule-based permissions.** Add `permission_rules: list[Callable[[str, dict], Permission | None]]` to `Harness`, so it can change the tool-level permission based on the input. E.g. the `write` tool is "auto" for `test_*.py` files and "approval" for everything else.

**🟡 E3 — The long-running pattern.** Add an "initializer" mode to the mini harness: on the first run it should create `features.json` (5 features, all `"passing": false`) and `PROGRESS.md`. Every subsequent run should complete and mark a single feature. Inspect the state after 3 runs.

<details><summary>Hint</summary>
Add the session-start ritual to the system prompt: "1) read PROGRESS.md and features.json 2) run the existing tests 3) pick the FIRST feature with passing=false 4) implement + test it 5) set passing=true, add a note to PROGRESS.md". Giving it a dedicated tool (`mark_feature(name)`) that can only change the `passing` field of `features.json` prevents the model from accidentally rewriting the list — that's a **harness decision**.
</details>

**🔴 E4 — Same task, three harnesses.** Solve the task "clean a CSV and produce a summary report" with (a) `mini_harness.py`, (b) the Agent SDK in the style of `agent_sdk_example.py`, (c) Claude Code headless (`claude -p`). Write a decision note comparing line count, cost (tokens), success and controllability.

**🔴 E5 — Cruft hunt.** Audit an agent codebase you wrote yourself (or an old one you found online) against the table in 1.5. For each finding: line, type of cruft, why it's no longer needed/harmful, the suggested change.

---

## ✅ 7. Test yourself

1. List the 7 responsibilities of a harness.
2. What's the fundamental difference between the Agent SDK and Managed Agents?
3. Why does it matter that the "feature list" is JSON for long-running agents?
4. What should you re-evaluate in your harness after a model upgrade?

<details><summary>Answers</summary>

1. Loop, tools, permissions, extension points (hooks), context management, observability, budget/safety net.
2. The Agent SDK gives you the harness but you host it; with Managed Agents, Anthropic runs both the harness and the per-session sandbox infrastructure.
3. It's structured and can be updated in a narrowly scoped way (only the status field); it makes it harder for the model to overwrite it wholesale with "all done" and enables programmatic checks.
4. Turn limits, repeated reminders, excessive emphasis in the prompt, old API parameters, the context trimming strategy — re-measuring all of them with evals.
</details>

## 📌 Summary
- Agent quality = model × harness.
- 7 responsibilities: loop, tools, permissions, hooks, context, observability, budget.
- Write it by hand first, understand it; in production choose the option where you own the least code.
- Long jobs: initializer + progress file + structured feature list + verification at the start of each session.
- As models change, tear down scaffolding while measuring.

➡️ Next: [Module 13 — Multi-Agent Systems](../13-multi-agent/) · Later: [Module 16 — Verification](../16-verification/) and [Module 17 — Loop & Graph Engineering](../17-loop-and-graph-engineering/) build directly on this module.
