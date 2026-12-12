# Module 17 — Loop & Graph Engineering: Stop Being the One Who Prompts

> **Level:** 🟣 Autonomous systems · **Time:** ~8 hours · **Prerequisite:** Modules 05, 12, 13, 16

## 🎯 Learning objectives
- Place prompt, context, harness, loop and graph engineering in **one stack** and diagnose which layer is broken.
- Design a loop with a real check and **three honest exits** (success, budget, stall); recognize loop pathologies.
- Use Claude Code's loop tools deliberately: `/goal`, `/loop`, Stop hooks, cloud scheduled tasks (formerly routines).
- Design a graph: nodes, edges, state; cut fake edges; know which nodes should be **code, not models**.
- Choose an **autonomy level** for a task and write the contract that makes it defensible.

---

## 🧠 1. Concept: Five levels, one question

Every level answers the same question with a bigger answer: **what does the model get to work with?**

```
L1 PROMPT   ─ you hand it a sentence            (you are the loop)
L2 CONTEXT  ─ you hand it a window              (Module 06)
L3 HARNESS  ─ you hand it an environment        (Modules 07-12)
L4 LOOP     ─ you hand it a schedule/goal       (you stop typing)
L5 GRAPH    ─ you hand it the shape of the job  (a fleet runs it)
```

Each level wraps the one below it; nothing expires when a new model ships. Boris Cherny's three-line version: **harness is the space the agent works in, the loop is the time it keeps trying, the graph is the route the work follows.**

> "Loop engineering is replacing yourself as the person who prompts the agent." — Addy Osmani. Cherny: "I don't prompt Claude anymore… my job is to write loops."

### 1.1 Which layer is broken? (diagnose before you fix)

| Symptom | Likely layer | First fix |
|---|---|---|
| Misunderstands the wording of the ask | Prompt | Rewrite; add one example |
| Fluent but wrong / outdated / "doesn't know the codebase" | Context | Add the right file/doc/rule; remove noise |
| Picks the wrong tool | Context | Fewer tools, clearer descriptions |
| Says "done" without proof; does something unapproved; forgets between sessions | Harness | Evidence gate, permissions outside the model, state file |
| Never finishes, or finishes wrong | Loop | Verifiable goal + a check that can fail |
| Repeats the same action | Loop | Memory + no-progress (stall) detector |
| Double writes, hangs on a subprocess | Harness | Idempotent retries, timeouts, kill switch |
| Several agents duplicate work or collide | Graph | Design the split, ownership and joins |

**Rule:** If verification never runs, no prompt edit helps. Fix outer layers first.

---

## 🔁 2. Loop engineering

### 2.1 A loop is a check that can fail

Strip everything away and a loop is: **produce → check → correct → repeat until green.** The check is the whole thing. Without something that can fail the work while you're away, you don't have a loop — you have a scheduler.

Write the condition first, and write it so a program could evaluate it:

```
GREEN         the test suite exits 0
GREEN         every claim carries a source line
GREEN         the diff touches only files listed in the plan
NOT A CHECK   the output looks good
NOT A CHECK   the model says it is confident
NOT A CHECK   no errors were raised        ← absence of an error is not evidence
```

### 2.2 Anatomy of a loop

| Part | Question | Bad-design symptom |
|---|---|---|
| **Trigger** | What starts the run? (you, a timer, a webhook, a failed CI) | You still paste prompts manually |
| **Goal** | What verifiable state ends it? | "Finishes" but tests fail |
| **Actions** | Which tools may it use? | Can't reach GitHub/DB, or can reach too much |
| **Verification** | How is progress checked? | Infinite loop or premature stop |
| **Memory / state** | What persists between iterations? | Re-reads the same files, repeats edits |
| **Brakes** | Budget, stall rule, max iterations | Spends money all night |

A loop spec is architecture, not phrasing:

```yaml
name: morning_p1_triage
trigger: cron "0 8 * * 1-5"
goal: zero open issues labeled P1 without an assignee
actions: [github.list_issues, github.comment, github.assign]
verify: script checks the assignee field of every P1 issue
memory: STATE.md — issue IDs triaged this week
max_iterations: 20
human_gate: none (read/write on issues only)
```

### 2.3 The loop ladder

```
L0  AGENT LOOP        model → tool → result → model          seconds   (comes free with Claude Code)
L1  VERIFY LOOP       act → deterministic check → fix         minutes   (Stop hook, check.sh)
L2  EVALUATOR LOOP    generator → separate evaluator → fix    min-hours (Module 16 verifier)
L3  SESSION LOOP      fresh session → same goal → resume      hours-days (/goal, Ralph, PROGRESS.md)
L4  SCHEDULED LOOP    timer or event → run → report           days-weeks (/loop, cloud scheduled tasks)
L5  IMPROVEMENT LOOP  runs → traces → change the harness      weeks-months
```

Climb only when the level below is solid. **L0-L4 change the work; L5 changes the system that does the work** (a repeated failure in traces becomes a lint rule, a skill edit, a tool fix or a new check — tested against past runs before it ships).

- **L3, the Ralph pattern:** in its purest form a bash loop — `while :; do cat PROMPT.md | claude -p; done` — where each iteration reads the spec and a plan file, does the most important unfinished thing, runs the tests and exits; files carry the memory. Its structured cousin is the long-running harness from Module 12 (feature list + progress file + one feature per session).

### 2.4 Three honest exits (and one dishonest one)

```
SUCCESS  the evidence says done            tests green, score ≥ threshold
BUDGET   you ran out of what you allowed   turns, tokens, dollars, wall-clock
STALL    more iterations stopped helping   no new passing tests in K rounds; 2 "dry" rounds
```

The dishonest exit is *the model deciding it's done*. Every loop needs a success exit and a budget exit; the **stall exit** is the one people forget and the one that saves the most money. Measure the distance to the goal each round:

```
failing tests         12 → 7 → 4 → 4 → 4     stalled      → change the plan, not the code
evaluator score       5.1 → 6.8 → 7.2 → 7.3  flattening
open review comments  9 → 3 → 5              diverging: fixes create problems
```

Default: if the distance didn't shrink in two consecutive rounds, stop and change something other than the code (the plan, the check, the model) — or hand it to a human. "A fourth identical iteration is not persistence. It is a bug with a budget."

### 2.5 Classify the failure, then cap the attempts

| Failure | Response |
|---|---|
| Timeout / overloaded | Retry with backoff |
| Bad tool arguments | Repair the call |
| Missing information | Go fetch it |
| Test failure | Change the code, **never the test** |
| Permission denied | Ask a human |
| Same failure twice, nothing changed | **Stop** and write down what was tried |

Three attempts, then escalate, is a sane default (the same number the Claude Code team uses — Module 16).

### 2.6 Loop pathologies

```
SPINNING         same action, same error, again          → missing feedback
OSCILLATING      fix A breaks B, fix B breaks A          → run all checks each round
GOAL DRIFT       solves an easier problem                → no contract
REWARD HACKING   edits the check instead of the code     → actor can write the check
PREMATURE DONE   stops before the work is done           → the model owns the stop rule
CONTEXT ROT      quality falls as turns pile up          → compaction / fresh session + state file
RUNAWAY FAN-OUT  50 agents for a simple question         → effort rule (Module 13)
```

### 2.7 Loops in Claude Code (December 2026)

| Tool | Next turn starts when | Stops when | Notes |
|---|---|---|---|
| **`/goal <condition>`** | The previous turn ends | A small fast model judges the condition met (or impossible), an unrecoverable error, or `/goal clear` | The evaluator **only sees the transcript** — it doesn't run commands or read files. Write "the test output shows 0 failures", not "the code is correct", and add a cap: `… or stop after 20 turns`. Doesn't change permission mode: use auto mode for unattended turns. Works with `claude -p "/goal …"`. |
| **`/loop [interval] [prompt]`** | An interval elapses (or Claude picks 1 min-1 h if you omit it) | You cancel it, or 30 days pass | Fires only while the session is open and idle. Bare `/loop` runs a built-in maintenance prompt, or your `.claude/loop.md`. |
| **Stop hook** | The previous turn ends | Your script/prompt decides | Lives in settings, applies to every session; deterministic checks (exit 2 blocks the stop). |
| **Cloud scheduled tasks** (formerly *routines*) | Schedule, API call or GitHub event | — | Run on Anthropic's cloud with a fresh clone; your laptop can be off. Min interval 1 h. |
| **Desktop scheduled tasks** | Schedule | — | Run on your machine with local files. |
| **Monitor tool** | A background script prints a line | — | Wake on change instead of polling; a poll every 5 minutes pays tokens to learn nothing happened. |

```text
/goal all tests in tests/auth pass, no file outside src/auth is modified, and the test output is shown — or stop after 20 turns
/loop 30m read STATE.md, pick the top open bug, fix it in a worktree, run ./check.sh, open a PR, write what you did to STATE.md
```

> ⚠️ **Outdated-knowledge trap:** Many 2026 posts say `/loop` tasks expire after 7 days and call cloud scheduled tasks "routines". Since late 2026 recurring tasks expire after **30 days** and the docs call them **cloud scheduled tasks (formerly routines)**. Check [code.claude.com/docs/en/scheduled-tasks](https://code.claude.com/docs/en/scheduled-tasks).

---

## 🕸️ 3. Graph engineering

A loop makes **one unit of work** correct. It can't decide which units exist, their order, or notice that two of five steps never needed to wait for each other. That's the graph's job. **The loop lives inside a node; the graph lives between nodes.**

### 3.1 Three primitives

- **Node:** one bounded job — one input in, one output out, ideally one verb ("classify", "fix", "review"). Two verbs = two nodes.
- **Edge:** a dependency — this node's output feeds that node's input. Edges can be unconditional or conditional (routing).
- **State:** what flows along the edges and survives between runs (a typed object, a `STATE.md`). **Whitelist, don't broadcast:** each node gets only the slice it needs.

### 3.2 Cut the fake edges

"And then" is not an edge. *"Summarize the file and then check the weather"* has no edge — the weather doesn't consume the summary. For every arrow in your pipeline ask: **does the next step read the previous step's output? If you can't name the variable that crosses, there's no edge and the wait is pure waste.** Cutting fake edges usually turns a line into a diamond:

```
            ┌─▶ worker A ─┐
 split ─────┼─▶ worker B ─┼──▶ verify (try to kill each finding) ──▶ merge (code) ──▶ write-up
            └─▶ worker C ─┘
```

### 3.3 Four kinds of node — one of them isn't a model

| Node | Job | Watch out |
|---|---|---|
| **Splitter** | Cuts the work into units | Decides the most. Split by the right dimension (by blast radius, not by folder) |
| **Worker** | One unit, one lens, **its own context** | Shared windows make workers converge: you pay 4× for one opinion with three echoes |
| **Code node** | Merge, dedupe, rank, diff, compare | If you can describe it without "judge, decide, assess, summarize", it's code — zero tokens, zero variance |
| **Gate** | Pass/fail on the evidence | Hard gate > soft gate > human gate (Module 16) |

"A graph where every edge is an agent pays rent on its own wiring."

### 3.4 Return paths: correction and learning

- **Correction edge (short):** a gate rejects *one unit* back to the node that produced it. Return **the unit, not the batch** — sending four slices back because one failed turns one failure into four uncertain outcomes. A return carries: `UNIT · VERDICT · REASON · EVIDENCE · SCOPE ("fix this file only")`. Cap at 3 attempts; after that the plan is wrong.
- **Learning edge (long):** an accepted result goes back to the **splitter** as a *constraint* for every future run ("adapters preserve keyword args exactly"). The tell of a missing learning edge: a system that is fast and never gets smarter.

### 3.5 Open gates on blast radius, not confidence

Confidence is the one input the model can influence. Sort work by **how expensive the mistake is to undo**:

| Lane | Examples | Gate |
|---|---|---|
| Reversible & contained | copy change, a test, an isolated function with coverage | Opens first; deterministic checks |
| Reversible but wide | shared utility, schema addition | Deterministic checks + clean trajectory + reviewer |
| Hard to reverse | migrations, deletions, production data, money | **Lane closed** — a human decides, regardless of score |

A closed lane is not "a very high threshold": thresholds get adjusted in a hurry; closed lanes stay closed. Enforce critical routing rules **in edge code, not in prompts** ("never send `src/billing/` failures to the auto-fixer").

### 3.6 Two rules that keep a graph fast and cheap

1. Wait for all results **only** where a node truly needs all of them (dedupe, ranking). Elsewhere, let each item flow straight to its next node.
2. **Tier the models:** a cheap model on the repetitive fan-out nodes; the strongest model only on verdicts and the merge. (Anthropic's advisor results: Sonnet + an Opus advisor scored higher on SWE-bench Multilingual *and* cost less per task than Sonnet alone. In Claude Code: `claude --model sonnet --advisor opus`, or subagents with a `model:` field — Module 09.)

### 3.7 Graphs in Claude Code: dynamic workflows

Claude Code's **dynamic workflows** move the plan into code: Claude writes a JavaScript script, a runtime executes it in the background and spawns dozens to hundreds of subagents; the orchestration itself costs no model tokens and intermediate results live in script variables, not in Claude's context. Ask for one ("use a workflow to…" or the keyword `ultracode`), watch it with `/workflows`, save it as a command in `.claude/workflows/`. Try the bundled `/deep-research`.

```javascript
// split → fan out → verify → merge, as a workflow script
const parts = await agent(`Split this audit into independent parts: ${args.task}`, { schema: PARTS });
const findings = (await parallel(parts.items.map(p => () =>
  agent(`Audit ${p.path}. Return every finding.`, { schema: FINDINGS })
))).filter(Boolean).flatMap(r => r.items);
const verified = (await parallel(findings.map(f => () =>
  agent(`Try to disprove this finding: ${f.claim}`, { schema: VERDICT })
))).filter(v => v?.holds);
return agent(`Write the report from these verified findings: ${JSON.stringify(verified)}`);
```

Limits worth knowing: up to 16 concurrent agents by default, 1,000 `agent()` calls per run, no mid-run user input (run each stage as its own workflow if you need sign-off between stages), `Date.now()`/`Math.random()` throw so a relaunch replays the same calls.

### 3.8 When a graph is the wrong answer

Most tasks don't need a graph. Build one only if **all four** hold:
1. The work repeats (it's worth designing once).
2. Different inputs need genuinely different handling.
3. The builder and the approver should be different.
4. There are independent subtasks that can run in parallel.

> "If your loop works, don't break it with a graph. If your loop is the bottleneck, the graph is the fix." And remember Module 13: coding work is tightly coupled — parallel *writers* collide; parallel *readers/reviewers* shine.

---

## 🎚️ 4. Autonomy levels: what level does this task deserve?

| Level | Name | You… | Fits |
|---|---|---|---|
| 0 | Assist | Decide every action | Delicate work, forming your own judgment |
| 1 | Supervised action | Approve each consequential step | Exploration close to the unknown. Failure mode: approval fatigue |
| 2 | Scoped delegation | Hand off a bounded task with "done when" | Most day-to-day work |
| 3 | Goal-driven | Set a measurable goal (`/goal`, `/loop`) | Success conditions that can be stated precisely |
| 4 | Parallel delegation | Split work across isolated agents/worktrees | Work that splits cleanly. Failure mode: false parallelism |
| 5 | Managed by exception | Define success and policy; a manager agent dispatches, verifies, escalates | Coordination fully encoded |

**Risk and reversibility set the ceiling; verification sets the level.** Three questions decide whether something is really high-autonomy: *How quickly will we know we're wrong? How cleanly can we undo it? What would prove we're right?* If the answers are "slowly, painfully, by trusting the summary", it isn't.

### 4.1 The task contract (write it before every unattended run)

```markdown
# TASK CONTRACT
Goal:          <an outcome, not an activity>
Scope:         <where it may work; allowed techniques>
Non-goals:     <what is explicitly out>
Tools/perms:   <what it may touch; branch it may push to>
Done when:     <measurable; e.g. ./check.sh prints GATE: PASS, pasted>
Evidence:      <tests, screenshots, logs — independent of the agent>
Escalation:    <who, when; "if blocked: stop, write STATE.md, don't guess">
Budget:        <turns / tokens / dollars / wall-clock / max parallelism>
```

### 4.2 Four anti-patterns
- **Autonomy as status:** running agents "hotter" than verification supports.
- **Permission laundering:** approval fatigue → granting far broader access than needed. Fix with sandboxes, scoped writable roots, allowlisted commands, hooks.
- **Summary substitution:** the agent's summary replaces review. Demand the evidence packet.
- **Fleet cosplay:** dozens of agents, but a human hand-carries every dependency. Encode shared state and ownership first.

### 4.3 The human's job doesn't disappear — it moves
Put the human on **one** step: the point of highest consequence and lowest reversibility (approve the merge, choose which fixes ship). A human in the middle of a graph becomes its slowest node. And guard against **comprehension debt** (code ships that nobody understands) and **cognitive surrender** (accepting whatever comes back): read the diffs that matter, spot-check what the gate approved, and keep autonomous graphs on small, machine-checkable work.

---

## 📍 5. When do you climb?

- Level 3 → 4 (loop): when a single well-harnessed session can finish a task **without you** — parallel sessions only pay off after that.
- Level 4 → 5 (graph): when the loop is the bottleneck *and* the four-question filter passes.
- Climb **one axis at a time**: first a supervised single agent with defensible evidence, then parallel *read-heavy* work, then parallel writers on separate worktrees with clear file ownership, then scheduling.

## ⚖️ 6. Pitfalls

| Pitfall | Fix |
|---|---|
| A loop with no check ("scheduler") | Write the GREEN condition first |
| Only a success exit | Add budget + stall exits |
| `/goal` condition the evaluator can't see ("code is correct") | Make Claude surface the evidence in the transcript |
| Polling every few minutes | Monitor tool / events / longer self-paced intervals |
| Graph built before the loop works | Get one loop reliable; then draw the graph |
| Agents for plumbing (merge/dedupe) | Code nodes |
| Whole batch returned on one failure | Return the unit with scope |
| Confidence-threshold gates | Blast-radius lanes; closed lanes for irreversible work |
| Skipping manual runs | Run manually ≥5 times, then schedule, then move to the cloud |

---

## 🪜 7. Step by step: from a manual task to a scheduled graph

1. **Pick one repeated task** (CI triage, dependency bumps, flaky-test hunting, lint debt).
2. **Write the contract and the GREEN condition** — before any prompt.
3. **Build the gate first** (Module 16). Everything gets easier once something can fail loudly.
4. **Make it a loop:** `/goal <condition> or stop after N turns`, with a `STATE.md` updated every step.
5. **Run it manually 5 times**, reading every diff. Fix the check, not the prompt.
6. **Sketch the graph on paper** only if the four-question filter passes: splitter, lanes, workers, code nodes, one gate, a correction edge, a learning edge.
7. **Schedule it** (`/loop` while you're around → cloud scheduled task when you trust it), with a budget and an escalation path.
8. **Add the L5 improvement loop:** a weekly look at traces → one harness change → re-run past cases.

---

## 💻 8. Examples

| File | Content |
|---|---|
| [`examples/loop_controller.py`](examples/loop_controller.py) | A reusable loop controller with SUCCESS / BUDGET / STALL exits, failure classification and a `STATE.md` handoff. Demo: Claude fixes a buggy module until `pytest` is green. `--dry-run` simulates the exits without API calls. |
| [`examples/graph_diamond.py`](examples/graph_diamond.py) | The diamond graph in plain Python: splitter → parallel workers (cheap model, isolated contexts) → skeptic gate (strong model tries to disprove each finding) → **code-node** merge → write-up. Prints token usage per node type. |
| [`templates/TASK_CONTRACT.md`](templates/TASK_CONTRACT.md) · [`templates/STATE.md`](templates/STATE.md) · [`templates/loop.md`](templates/loop.md) | Copy-paste templates for unattended runs. |

```bash
python modules/17-loop-and-graph-engineering/examples/loop_controller.py --dry-run
python modules/17-loop-and-graph-engineering/examples/loop_controller.py
python modules/17-loop-and-graph-engineering/examples/graph_diamond.py modules/12-harness-engineering/examples
```

---

## 🏋️ 9. Exercises

**🟢 E1 — Layer diagnosis.** Take the last three times an agent disappointed you. For each, name the layer from the table in 1.1 and the first fix. How many were *actually* prompt problems?

**🟢 E2 — A `/goal` that the evaluator can judge.** Rewrite these conditions so the evaluator can see the evidence: (a) "the bug is fixed", (b) "the docs are up to date", (c) "performance is better". Add a turn cap to each.

**🟡 E3 — Stall detector.** Run `loop_controller.py --dry-run` and read how each exit triggers. Then change `STALL_ROUNDS` to 1 and to 4. Which setting wastes money, and which gives up on progress that was about to come?

**🟡 E4 — Cut the fake edges.** Write down a 5-step pipeline you run (or an agent prompt with "first… then… then…"). For every arrow, name the variable that crosses. Redraw it as a graph. How many steps can run in parallel?

**🔴 E5 — Your first graph.** Extend `graph_diamond.py`: (a) add a **correction edge** that sends a rejected finding back to its worker once, with scope; (b) add a **learning edge** that writes accepted-pattern constraints to `lessons.md` and feeds them to the splitter on the next run. Compare run 1 vs run 2.

**🔴 E6 — Autonomy calibration.** Review your last ten agent-assisted tasks. For each, record: autonomy level used, risk, reversibility, evidence produced, review time, rework needed, and whether you'd use the same level next time. What one change would let you safely move one level up on the most common task?

<details><summary>Hint for E2</summary>
(a) "The reproduction test <code>test_issue_123</code> fails before the change and passes after it; the full suite output shows 0 failures — or stop after 15 turns." (b) "Every public function listed by <code>python scripts/list_api.py</code> appears in docs/api.md, and Claude has pasted the script's diff output showing no missing entries — or stop after 10 turns." (c) "<code>python bench.py</code> output shows p95 below 120 ms in 3 consecutive runs, pasted in the transcript — or stop after 20 turns."
</details>

---

## ✅ 10. Test yourself

1. What's the one-line definition of loop engineering?
2. Name the three honest exits of a loop. Which one is usually forgotten?
3. Why can't `/goal`'s evaluator confirm "the code is correct"?
4. What makes an edge "fake"?
5. Which node types should usually be code instead of a model?
6. Why open gates on blast radius instead of confidence?
7. Name the four questions that decide whether you need a graph.

<details><summary>Answers</summary>

1. Replacing yourself as the person who prompts the agent: a system triggers runs, checks results and decides the next step.
2. Success (evidence), budget (limits), stall (no progress in K rounds). The stall exit.
3. It only reads the conversation; it doesn't run commands or read files. Claude has to surface the evidence (e.g. test output).
4. No data crosses it: the next step doesn't read the previous step's output; it's just the order you typed things in.
5. Merge, dedupe, rank, compare, diff — anything with exactly one correct answer.
6. Confidence is the input the model can influence; the cost of undoing a mistake is a property of the change, not of the model's mood.
7. Does it repeat? Do different inputs need different handling? Should the builder and approver differ? Are there independent subtasks?
</details>

## 📌 Summary
- Prompt → context → harness → loop → graph: each level wraps the one below. Diagnose the layer before fixing.
- A loop is a check that can fail, with success, budget and stall exits.
- `/goal` = condition checked each turn (transcript only); `/loop` = interval; Stop hook = deterministic; cloud scheduled tasks = laptop off.
- A graph = nodes, edges, state. Cut fake edges, use code nodes, return the unit, gate on blast radius, tier models.
- Pick the autonomy level the verification supports; write the contract; put the human on the one irreversible step.

➡️ Next: [Module 18 — Managed Agents](../18-managed-agents/) · Apply it: [Capstone project — stretch goals](../../capstone-project/)
