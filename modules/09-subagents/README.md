# Module 09 — Subagents

> **Level:** 🔵 Intermediate-Advanced · **Time:** ~3 hours · **Prerequisite:** Modules 06, 07

## 🎯 Learning objectives
- Explain the problem a subagent solves (context pollution, specialization, parallelism).
- Define focused subagents with restricted tools under `.claude/agents/`.
- Write a good delegation prompt and use the returned summary correctly.
- Know when a subagent does **harm**.

---

## 🧠 1. Concept: A clean desk and a report

A subagent is a separate agent, running **in its own context window**, to which the main agent delegates a task.

```
Main agent (context: 40K)
   │  "find all the token validation points in the auth module" (delegation prompt)
   ▼
Explore subagent (clean context) ── reads 30 files, runs 25 greps (spends ≈80K tokens)
   │
   └─▶ Returns a 1.5K-token summary to the main agent: "there are 5 points: a.py:42, ..."
Main agent (context: 41.5K)  ← the 80K of exploration noise did NOT enter the main context
```

Important properties:
- **Context isolation:** The subagent doesn't see the main conversation history; it sees only the delegation prompt. Only its **final message/summary** returns to the main agent.
- It can have **its own system prompt, tools, permissions and model**.
- **It can run in parallel:** several subagents can do different jobs at the same time.

### 1.1 Built-in subagents (Claude Code)

| Name | What it does |
|---|---|
| **Explore** | Fast, read-only codebase research (no Edit/Write) |
| **Plan** | Designs an implementation plan in plan mode |
| **general-purpose** | Multi-step work that requires exploration + changes |

### 1.2 Defining your own subagent

`.claude/agents/code-reviewer.md` (project) or `~/.claude/agents/` (personal):

```markdown
---
name: code-reviewer
description: Reviews code changes for quality, security and project rules. Use PROACTIVELY after code is written or changed.
tools: Read, Grep, Glob, Bash(git diff:*)
model: sonnet
---
You are a senior code reviewer. ...
```

| Field | Purpose |
|---|---|
| `name`, `description` | Required. The `description` lets the main agent decide when to delegate (the phrase "use proactively" encourages delegation) |
| `tools` | Allowed tools (inherits all if omitted). **Restrict them!** |
| `disallowedTools` | Forbidden tools |
| `model` | `sonnet`, `opus`, `haiku`, a full model ID, or `inherit` |
| `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `isolation: worktree` | Advanced settings |

Ways to invoke: automatic delegation (based on the description), natural language ("use the code-reviewer subagent"), mentioning it with `@"code-reviewer (agent)"`, or starting the whole session as a subagent (`claude --agent code-reviewer`). Create/manage them interactively with the `/agents` command.

### 1.3 Model routing: digger, builder, judge

Don't make one model do every job. A common, cost-effective split:

| Role | Model | Tools | Job |
|---|---|---|---|
| **Digger** (search, grep, run tests) | `haiku` | Read, Grep, Glob (+ Bash for tests) | Find files/call sites, run the suite, report only failures |
| **Builder** (main session) | `sonnet` or `opus` | Everything the task needs | Plan and write the code |
| **Judge** (reviewer) | the strongest you have | **Read-only** | Wakes at 3 moments: before the plan locks, when the same error hits twice, before "done" |

Encode the routing in CLAUDE.md ("repo search and test runs go to haiku subagents; call the reviewer before a plan locks, after the same error twice, and before done; no proof, no done").

**The advisor alternative:** `claude --model sonnet --advisor opus` (or `/advisor opus`) lets the main model consult a stronger model server-side at decision points; the advisor sees the whole conversation. Anthropic reports that pairings like Sonnet + Opus advisor can score higher *and* cost less per task than running the stronger model throughout. Use subagents when you want a fixed role with restricted tools; the advisor when you want judgment on demand.

> ⚠️ **Subagents don't make Claude smarter by default.** Claude delegates on its own, so you rarely need to ask. Ask explicitly only for substantial, standalone work (long audits, migrations). For small jobs subagents multiply cost and latency; for agents you build, **a single agent with skills often beats a subagent design** on quality, cost and latency.

---

## 📍 2. When a subagent?

✅ **Good uses:**
- **High-volume reading:** codebase research, log analysis, scanning documentation. When the result is small and the process is big.
- **An independent second pair of eyes:** code review, test writing — a fresh context free of the main agent's bias toward "liking what it wrote itself".
- **Parallel independent jobs:** reviewing 5 different modules at the same time.
- **Restricted privileges:** a read-only researcher, a test runner that can only run tests.
- **Cost:** routing simple reading jobs to a cheap model (`haiku`).

❌ **Bad uses:**
- Tightly coupled work that needs constant coordination (e.g. two agents editing the same file).
- Very small jobs: the cost of delegation itself (a new context, writing the prompt) exceeds the gain.
- Jobs where *details* the main agent needs to know would get lost in the summary.

## ⚖️ 3. Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| A weak delegation prompt | The subagent researches the wrong thing | Give the goal, scope, output format, definition of "done" |
| Missing context | The subagent doesn't know about a decision from the main conversation | Write the necessary decisions explicitly into the delegation prompt |
| Bloated return | The subagent returns a 20K-token report | "At most 300 words, with file:line references" |
| All tools for everyone | A reviewer that should be read-only edits files | Restrict with `tools` |
| Too many subagents | Descriptions fill the context, wrong choices | A small number of clearly distinct subagents |

---

## 🪜 4. Step by step: an effective subagent

1. **Pick a single responsibility.** "Code reviewer", "test runner", "documentation researcher".
2. **Write the `description` with a trigger condition:** "Use when X".
3. **Reduce the tools to the minimum.** Reviewer: Read/Grep/Glob. Test runner: Read + `Bash(npm test:*)`.
4. **Define the working method + output format** in the system prompt. ⚠️ The output format should be what the main agent will use (short, structured, with references).
5. **Choose the model deliberately:** deep reasoning → `opus`/`inherit`; high-volume simple reading → `haiku`.
6. **Test it:** say "review the latest change with code-reviewer"; check the size and quality of what comes back.
7. **Commit it to the project** (`.claude/agents/`) so the team can use it too.

---

## 💻 5. Examples

[`example-agents/.claude/agents/`](example-agents/.claude/agents/):
- [`code-reviewer.md`](example-agents/.claude/agents/code-reviewer.md) — a read-only reviewer that returns structured findings.
- [`test-runner.md`](example-agents/.claude/agents/test-runner.md) — a worker on a cheap model that runs the tests and summarizes only the failures.
- [`docs-researcher.md`](example-agents/.claude/agents/docs-researcher.md) — a researcher that searches the web and brings back a summary with sources.

---

## 🏋️ 6. Exercises

**🟢 E1 — Compare with Explore.** In a medium-sized repo, ask "how does feature X work?" first directly, then by saying "research it with the Explore subagent". Compare the main context size with `/context` in both cases.

**🟡 E2 — Test runner.** Adapt `test-runner.md` to your own project's test command. Measure the size of the summary returned to the main agent on a 300-test run. Why is this pattern so valuable with large test outputs?

**🔴 E3 — A parallel review pipeline.** Define three subagents: `security-reviewer`, `performance-reviewer`, `readability-reviewer`. Tell Claude "have the latest PR reviewed by the three reviewers in parallel and merge the findings in order of severity". Which pattern from Module 05 is this the Claude Code equivalent of?

<details><summary>Answer</summary>
Parallelization (sectioning) + synthesis. The main agent acts like an orchestrator; since there are 3 fixed perspectives, it's parallelization rather than full orchestrator-workers.
</details>

---

## ✅ 7. Test yourself

1. Does a subagent see the main conversation's history?
2. What's the most fundamental thing a subagent gives the main agent?
3. Why shouldn't a code reviewer be given the Edit tool?
4. When is using a subagent harmful?

<details><summary>Answers</summary>

1. No; it sees only the delegation prompt (except for forks).
2. Keeping the main context clean: only the summary of high-volume work comes back.
3. The principle of least privilege: its task is reviewing; edit permission carries the risk of accidental changes and blurs the role.
4. For work that needs tight coordination or very small jobs; when details would get lost in the summary.
</details>

## 📌 Summary
- Subagent = clean context + restricted tools + a summary return.
- A single responsibility, a clear `description`, minimum tools, a clear output format.
- Shines at high-volume reading and independent review; harmful for tightly coupled work.

➡️ Next: [Module 10 — Hooks](../10-hooks/)
