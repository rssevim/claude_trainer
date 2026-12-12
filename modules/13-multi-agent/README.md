# Module 13 — Multi-Agent Systems

> **Level:** 🔴 Expert · **Time:** ~5 hours · **Prerequisite:** Modules 05, 09, 12

## 🎯 Learning objectives
- Distinguish **when** multi-agent adds value and when it's just cost.
- Build the orchestrator-workers (lead + subagents) architecture; write delegation prompts.
- Implement fan-out / fan-in, parallel execution and result synthesis.
- Know the failure modes specific to multi-agent systems and the need for observability.

---

## 🧠 1. Concept

Multi-agent system = several LLM agents dividing up the work toward one goal. Its most common and proven form is **orchestrator-workers**:

```
                    ┌──────────────── Lead agent (orchestrator) ───────────────┐
                    │ plan → write subtasks → launch workers → synthesize      │
                    └──────┬──────────────────┬──────────────────┬─────────────┘
                           ▼                  ▼                  ▼
                     Worker agent 1     Worker agent 2     Worker agent 3   ← each with a clean context,
                     (its own tools)    (its own tools)    (its own tools)     in parallel, its own loop
                           └─────── dense summaries ────────┘
                                          ▼
                                 Lead: merge, new round if something's missing
```

### 1.1 Why does it work?

Lessons from Anthropic's research system:
- **Parallel exploration:** For questions that can be split into broad, independent directions (e.g. "find the boards of directors of all the technology companies in the S&P 500"), sub-agents research different directions at the same time.
- **Context compression:** Each worker spends many tokens in its own window and returns only the essence to the lead. In total, more information can be processed than would **fit in a single agent's context**.
- **Separation of concerns:** Each worker can have different tools, a different prompt, even a different model.

### 1.2 The price
- **The token cost is very high.** Multi-agent systems can spend many times more tokens than a single agent. Use them only if the value of the task justifies it.
- **Coordination complexity:** Duplicated work, conflicting results from workers that don't know about each other.
- **Bad for tightly coupled work:** In work like coding, where all the pieces are constantly interdependent, parallel agents collide. (That's why coding mostly prefers a single main agent + subagents that do *reading/research*.)

**Measured, not guessed: the PR review crew.** Anthropic's [pr-review-crew](https://github.com/anthropics/claude-quickstarts/tree/main/pr-review-crew) chains a bug hunter → a verifier that proves each bug with a failing test → a skeptic that scores whether it's worth fixing → a patcher → a reviewer. On 98 PRs with 73 known bugs:

| Setup | Known bugs fixed (of 73) | Other real faults fixed | $ per PR |
|---|---|---|---|
| Crew (default) | 52.7 | 117.3 | 1.03 |
| Single Fable session | 55.0 | 110.0 | 1.39 |
| Single Opus session | 50.0 | 88.0 | 0.70 |

The lesson: on the headline metric the crew barely beats one Opus session and costs ~50% more. It pulls ahead on *other real faults*, because the verifier and skeptic stages filter noise. Decide with numbers like these, not with the diagram.

**The opposite move: fold subagents back in.** [single-agent-loop-kit](https://github.com/anthropics/single-agent-loop-kit) helps move a router + specialist-subagents system toward **one loop that loads skills and tools on demand**: (1) measure the current system on an eval, (2) combine subagents that always run together, (3) fold each remaining subagent into a skill + tools in the main agent, one at a time, keeping it only if the eval score holds. Subagents that genuinely need their own context stay, called as tools.

### 1.3 The delegation prompt: the most critical part of multi-agent

The worker doesn't see the lead's conversation. Bad delegation → duplicated, incomplete or wrong work. A good delegation prompt contains:
1. **Goal:** Why this subtask exists, its place in the big picture.
2. **Scope and boundaries:** What to look at, and what *not* to look at (prevents overlap with other workers).
3. **Output format:** Exactly which fields, what length, with sources or not.
4. **Tool/source guidance:** Which sources are reliable, where to start.
5. **Effort scale:** "Simple verification, 3-5 tool calls is enough" vs. "deep research".

### 1.4 Other topologies

| Topology | Description | When |
|---|---|---|
| Orchestrator-workers | The lead plans, the workers execute | Parallelizable research/analysis |
| Pipeline | Agent A's output is agent B's input | Workflows with fixed stages (really a workflow) |
| Evaluator loop | A generator agent + an independent reviewer agent | A single output with a quality bar |
| Shared state / blackboard | Agents coordinate through a shared file/DB | Long-running, multi-session work |

In Claude Code: **subagents** (Module 09), parallel subagent calls, **agent teams** (a lead supervising peer sessions through a shared task list) and **dynamic workflows** (a script Claude writes that orchestrates dozens to hundreds of subagents — the plan lives in code, not in a context window); in Managed Agents: multi-agent / dynamic workflows.

> 🔭 Module 17 generalizes this module into **graph engineering**: nodes, edges and state; cutting fake dependencies; code nodes for merging; correction and learning edges; and gates that open on blast radius, not confidence.

---

## 📍 2. When multi-agent?

✅ Broad, parallelizable, **reading-heavy** tasks; a volume of information that doesn't fit in one context; high-value tasks.
❌ Simple tasks; tightly coupled writing work; a low budget; work where all agents constantly need the same information.

> Rule: **Measure the single agent first.** Only move to multi-agent once you see the single agent hitting its context or time limit.

## ⚖️ 3. Typical failure modes

| Failure | Symptom | Fix |
|---|---|---|
| Too many workers | 10 workers for a simple question | Effort-scaling rules in the lead prompt |
| Overlapping scope | Workers read the same sources | Explicit boundaries in the delegation |
| The telephone game | Details get lost in the summaries | Workers write important outputs to files and return a reference to the lead |
| The lead finishes too early | An incomplete synthesis | An explicit "done" criterion for the lead + an evaluator |
| Can't be debugged | It's unclear which worker broke | Log each worker's trace separately, with a worker ID |

---

## 🪜 4. Step by step

1. Start with a single agent and inspect its trace: is the bottleneck context, time or specialization?
2. Verify that the subtasks are **independent**.
3. Write the lead prompt: planning, effort scaling, a delegation template, synthesis rules.
4. Write the worker prompt and tools; structure the output format (structured output).
5. Run in parallel; define what the lead does on timeouts and errors.
6. Add **source/claim verification** to the synthesis (flag contradictions).
7. Eval: single agent vs multi-agent; quality **and** token cost.

---

## 💻 5. Example

[`examples/orchestrator_workers.py`](examples/orchestrator_workers.py) — The lead splits a research question into structured subtasks; the workers (Messages API + the server-side web search tool) research in parallel; the lead synthesizes a report with sources. Token usage is reported per role.

```bash
python modules/13-multi-agent/examples/orchestrator_workers.py "A comparison of open-source vector databases in 2026"
```

---

## 🏋️ 6. Exercises

**🟢 E1 — Cost table.** Run the example; note the token usage of the lead and the workers. Ask the same question to a single agent (with web search). Compare quality and cost.

**🟡 E2 — Effort scaling.** Add a rule to the lead prompt: "Simple factual question → 1 worker; comparison → 2-4 workers; broad research → 5+ workers". Test the behavior with questions of 3 different difficulties.

**🔴 E3 — A verifier agent.** After the synthesis, add an independent "verifier" agent: it should match each claim in the report to a source and flag claims without a source. The lead should start a second round to fix the flagged claims (at most 1 extra round).

---

## ✅ 7. Test yourself

1. Two fundamental advantages of multi-agent over a single agent?
2. Why do agents writing in parallel often give bad results on coding tasks?
3. The 5 elements of a good delegation prompt?

<details><summary>Answers</summary>

1. Parallel exploration (speed/coverage) and context compression (being able to process information that doesn't fit in a single window).
2. The pieces are tightly coupled; agents make conflicting changes without seeing each other's decisions.
3. Goal, scope/boundaries, output format, tool/source guidance, effort scale.
</details>

## 📌 Summary
- Multi-agent = parallelism + context compression, but a high token cost.
- Shines on reading-heavy, independent subtasks; harmful for tightly coupled work.
- The delegation prompt and the synthesis are everything. Measure the single agent first.

➡️ Next: [Module 14 — Evals](../14-evals/)
