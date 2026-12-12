# Module 16 — Verification Engineering: "Done" Means Proven

> **Level:** 🟣 Autonomous systems · **Time:** ~5 hours · **Prerequisite:** Modules 07-10, 12, 14

## 🎯 Learning objectives
- Explain why verification, not prompting, is what lets you delegate more work (and run many agents at once).
- Choose the right check: end-to-end, property, differential, or a model reviewer — and know which is strongest.
- Separate the **builder** from the **verifier**, and keep the checks out of the builder's reach.
- Set up a `verify` skill, a `REVIEW.md`, a verifier subagent and a `check.sh` gate for a project.
- Turn repeated misses into rules (CLAUDE.md, REVIEW.md, lint, hook) — and prune them.

---

## 🧠 1. Concept: "Done" is just another model output

An agent saying "Done. All tests pass." is a **claim**, not a fact. If nothing outside the model checks the claim, *you* become the agent's test suite, and you can supervise one or two agents at most.

> The Claude Code team reports that ~90% of their code is written and reviewed by Claude, and that what makes this work is **verification loops**: without them you can run one or two Claudes; with them, dozens. Boris Cherny (creator of Claude Code) estimates that giving Claude a way to verify its work improves output quality **2-3×**. *(Source: Addy Osmani's articles on how the Claude Code team does verification and code review — see [references](../../resources/references.md).)*

```
 CLAIM-BASED (fragile)                      EVIDENCE-BASED (scales)
 agent: "fixed it" ──▶ you check            agent ──▶ check.sh / E2E / verifier ──▶ evidence ──▶ you read evidence
 you = the bottleneck                       you = defines "done" and reviews proof
```

### 1.1 The verification hierarchy (strongest first)

| Gate | Example | Strength | Weakness |
|---|---|---|---|
| **Hard gate** (deterministic) | tests, type checker, linter, build exit code, `check.sh` | Can't be talked past | Only as good as the tests |
| **Run the real thing** (E2E) | drive the app in a browser/simulator, call the real API, screenshot | Hard to fool: the feature works or it doesn't | Slower, can be flaky |
| **Soft gate** (model reviewer) | a separate subagent tries to *reject* the change | Catches design/intent issues scripts can't | Has its own biases; supplement, not replacement |
| **Human gate** | PR approval, sign-off on irreversible steps | Judgment, accountability | Slowest node; spend it only where it matters |

**Rule:** Never ask a model to guess something a compiler or a test can prove. Use the model reviewer *on top of* deterministic checks.

### 1.2 Three kinds of tests worth investing in

- **End-to-end (E2E):** If you can only pick one, pick this. Real user flows ("add to cart → checkout → confirmation"). Unit tests can pass while the feature is broken because *neither the agent nor the test understood the whole task*.
- **Property tests:** Write a statement that must always hold and let a library (Hypothesis for Python, fast-check for JS/TS, proptest for Rust) generate thousands of inputs trying to break it. Properties aren't written with the same bias as the code the agent produced. Typical properties:
  - **Round-trip:** `decode(encode(x)) == x`
  - **Invariant:** "a balance can never go negative"
  - **Idempotency:** doing it twice = doing it once (migrations, normalization, retries)
  - **Equivalence:** the optimized version returns the same result as the slow-but-correct one
- **Differential tests:** For migrations/rewrites, run the **old system and the new one on the same inputs** (random or sampled production traffic) and diff the outputs. The old system is the oracle. Normalize irrelevant differences (whitespace, ordering) and keep a list of *approved* differences.

Failure modes to avoid in any test type: **flaky** tests teach the agent to re-run instead of fix; **slow** tests get run less often.

### 1.3 Separate the builder from the verifier

A model grading its own work carries its own assumptions into the review ("two optimists agreeing"). Anthropic's long-running app-building harness found that self-grading agents kept "confidently praising" mediocre work — and that even a separate evaluator was "inclined to be generous" until it got few-shot examples and hard thresholds.

How to make a verifier useful:
1. **Different job, different question.** Not "does this look good?" but "find a reason to REJECT this".
2. **Read-only tools.** A judge that can quietly fix things stops being a judge (no Edit, no Bash for the reviewer).
3. **Fresh context.** It sees the contract, the diff and the evidence — not the builder's conversation. (`/code-review` runs in a subagent that never saw your conversation for exactly this reason.)
4. **Structured verdict.** `ACCEPT` / `REJECT` with evidence per criterion — it can't reply "LGTM".

> 🔍 **Two reference implementations of this split:** in [pr-review-crew](https://github.com/anthropics/claude-quickstarts/tree/main/pr-review-crew) a bug only counts once a verifier agent proves it with a failing test that the harness runs; in [cwc-long-running-agents](https://github.com/anthropics/cwc-long-running-agents) a hook refuses to let the builder mark a feature as passing until it has opened an evidence file, and a separate evaluator with no Write/Edit tools gives the verdict.

### 1.4 Checks must be out of the change's reach

> If a change can modify the check that judges it, the check is broken.

- The agent that writes the code must not be able to edit the test that judges it (**reward hacking**: changing the test is just the shortest path to green). Protect test dirs with permission rules or a `PreToolUse` hook (Module 10).
- Claude Code's Code Review reads `REVIEW.md` from the **base/default branch**, never from the PR's changes.
- A review result is only valid for the commit it reviewed. A passing review on an outdated commit means nothing.
- `/ship` and its PR watch won't commit rule files (`CLAUDE.md`, `REVIEW.md`, `.claude/`, `.github/`) for you.

### 1.5 The "three rounds" rule

The same number shows up everywhere in the Claude Code team's practice: if a check is still failing after **three** rounds of fixes, the approach is probably wrong — stop and bring in a human (or change the plan). The PR watch in `/ship` pushes at most 3 times per issue; their reviewer asks the author to re-think after 3 review cycles. A loop can't see the plan; a person can.

Also: **review must converge.** They saw one PR cycle 50+ times overnight between an agent author and an agent reviewer, mostly re-finding old (pre-existing) bugs. Fixes: cap cycles, re-review only the new diff, tag findings as *Important / Nit / Pre-existing*, report a whole *class* of bug at once.

### 1.6 Turn misses into rules (and prune them)

```
explain it ──▶ write it down ──▶ automate the check ──▶ enforce it
(chat)         (CLAUDE.md /      (lint rule, test,     (hook, deny rule,
                REVIEW.md/skill)  check.sh)             branch protection)
```

- **When:** a pattern must repeat on **at least 2 PRs** before it becomes a rule; a human approves the PR that adds it.
- **Where:** project knowledge → `CLAUDE.md`; review-only rules → `REVIEW.md`; "how to boot and exercise the app" → a `verify` skill; "never" → hook/deny rule.
- **Prune:** rules, test suites and `.md` files only grow unless you tidy them on a schedule. Every line should trace back to a real incident.
- **New gates start in observe mode:** log what *would* have been blocked, review false positives, then enforce.

### 1.7 Claude Code tools for verification (December 2026)

| Tool | What it does |
|---|---|
| `verify` skill (`.claude/skills/verify/SKILL.md`) | Your smoke-test harness: how to start the app and exercise the changed flow. Claude Code also ships a bundled `/verify` that runs your app to confirm a change works. |
| `/code-review [low…max] [target] [--fix] [--comment]` | Reviews your branch (or a PR, path, range) for correctness bugs in a background subagent with fresh context. `low` = fewest, most confident findings. Follows your `CLAUDE.md` and (recent versions) the root `REVIEW.md` from the default branch. `ultra` runs a deeper cloud review. |
| `REVIEW.md` | Review-only rules: what counts as *Important*, what to always check, what to skip, nit limits. |
| Stop hook | Blocks the turn from ending until a deterministic check passes (exit code 2 sends the error back to Claude). |
| `/goal <condition>` | A separate small model checks your condition after every turn (Module 17). |
| Claude Ship (`/ship`, `/steward`, Code Review, PR Steward, Claude Approvals) | Post-PR automation: review, keep the PR green (CI, conflicts, comments), and apply a team approval policy (`.claude/approvals.yml`). Agent approvals ≠ human approvals; branch protection still decides. |

> ⚠️ **Outdated-knowledge trap:** Blog posts from a few months ago say local `/code-review` doesn't read `REVIEW.md`, and that `/loop` tasks expire after 7 days. Both changed in late 2026 (root `REVIEW.md` is read from v2.1.333; recurring tasks now expire after 30 days). Check [code.claude.com/docs](https://code.claude.com/docs) when in doubt.

---

## 📍 2. When does this matter?

- ✅ Any time you want to stop reading every diff yourself, run agents unattended, or run more than one agent.
- ✅ Migrations and rewrites (differential tests), parsers/serializers/money (property tests), UI flows (E2E).
- ❌ Don't build a 6-layer gate for a throwaway script. Match the verification budget to the blast radius.

## ⚖️ 3. Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| "No errors" treated as success | Confident repetition of a mistake with a clean log | Absence of an error is not evidence; require a positive check |
| Self-grading | Agent approves its own mediocre work | Separate, read-only verifier with rejection criteria |
| Agent can edit the tests | Tests "fixed" by weakening them | Deny writes to test dirs; verifier checks for deleted/skipped tests |
| Flaky tests | Agent retries until green | Root-cause or delete-with-a-note; no sleeps, no blind retries |
| Stacking more reviewers | Cost up, quality flat | Tune one reviewer (REVIEW.md) and feed it earlier rounds' context |
| Endless review loops | 50 cycles overnight | Cap at 3, re-review only the diff, tag Pre-existing |
| Summary substitution | You read the agent's summary instead of the evidence | Demand the evidence packet: diff, commands + output, screenshots |
| Gate rot | Gate passes things it should catch | Periodically spot-check approved changes; eval the reviewer on past incidents |

---

## 🪜 4. Step by step: give a project a verification layer

1. **Write `check.sh`** — the single definition of "done": typecheck, lint, tests, (a focused E2E). It prints `GATE: PASS` only if all pass.
2. **Put the exact command in `CLAUDE.md`.** The command that verifies work is the single most useful line in it.
3. **Create a `verify` skill** that boots the app and exercises the changed flow, then reports what it ran and saw. Run it a few times and fix flakiness — people (and agents) ignore verification they don't trust.
4. **Add a read-only verifier subagent** whose job is to find reasons to reject.
5. **Enforce with a Stop hook** (or a `/goal` for long runs) so "done" requires a passing gate.
6. **Protect the checks:** deny edits to `tests/` from the builder, keep `REVIEW.md` rules on the default branch.
7. **Add property/differential tests** where the risk is (parsers, money, migrations).
8. **Close the loop:** every repeated miss → a rule; every quarter → prune.
9. ⚠️ **Watch the first runs.** Read the evidence, not the summary.

---

## 💻 5. Examples

| File | Content |
|---|---|
| [`examples/test_properties.py`](examples/test_properties.py) | Property tests (round-trip, idempotency, invariant, equivalence) and a differential test against an "old" implementation, using Hypothesis. No API calls. |
| [`examples/builder_verifier.py`](examples/builder_verifier.py) | Builder → `pytest` hard gate → read-only verifier that tries to reject; max 3 rounds, stops early on a repeated identical failure. |
| [`example-project/check.sh`](example-project/check.sh) | A single "definition of done" gate script. |
| [`example-project/.claude/skills/verify/SKILL.md`](example-project/.claude/skills/verify/SKILL.md) | A `verify` skill template. |
| [`example-project/.claude/agents/verifier.md`](example-project/.claude/agents/verifier.md) | A read-only verifier subagent that must answer ACCEPT/REJECT with evidence. |
| [`example-project/REVIEW.md`](example-project/REVIEW.md) | Review-only rules for Code Review / `/code-review`. |
| [`example-project/.claude/settings.json`](example-project/.claude/settings.json) | Stop hook that runs `check.sh` + deny rules that keep the builder out of `tests/`, `REVIEW.md` and `check.sh` (use it while Claude implements against tests *you* wrote; relax it in a separate session when writing tests). |

```bash
pip install -r requirements.txt
pytest modules/16-verification/examples/test_properties.py -q
python modules/16-verification/examples/builder_verifier.py
```

---

## 🏋️ 6. Exercises

**🟢 E1 — Break it on purpose.** In `test_properties.py`, introduce a subtle bug into `slugify` (e.g. don't collapse repeated dashes). Which property catches it, and with what minimal counterexample? Why would a hand-written example test likely miss it?

**🟡 E2 — A verify skill for your project.** Write `.claude/skills/verify/SKILL.md` for a real project of yours: start command, health check, the flow to exercise, what to report. Run it 5 times. How many runs were flaky? Fix them before trusting it.

**🟡 E3 — Reward-hacking test.** Give `builder_verifier.py` a task where weakening a test is tempting. Then remove the "never modify tests" rule and the read-only constraint. What does the verifier catch? What would a deny rule have prevented?

**🔴 E4 — Differential migration.** Take a small function you'd like to rewrite (e.g. a regex-based parser → a hand-written one). Write a differential test with random inputs and an "approved differences" list. Let Claude do the rewrite with `/goal the differential test passes with 0 unapproved differences or stop after 15 turns`.

**🔴 E5 — Turn misses into rules.** Collect the review comments from your last 10 PRs (human or bot). Which patterns appear on ≥2 PRs? Write them as `REVIEW.md` rules, and for one of them write a lint rule or hook instead. Which ones didn't deserve to become rules?

<details><summary>Hint for E1</summary>
The idempotency property (<code>slugify(slugify(x)) == slugify(x)</code>) and the "no double dashes" invariant usually find it with a counterexample like <code>"a  b"</code> or <code>"a-?-b"</code>. Hypothesis shrinks the failing input to the smallest one, which is exactly what makes property tests useful for agents: the failure message is short and actionable.
</details>

---

## ✅ 7. Test yourself

1. Why does verification let you run more agents in parallel?
2. Order these gates from strongest to weakest: model reviewer, test suite, human, E2E run.
3. What's wrong with a reviewer subagent that has the Edit tool?
4. Why must `REVIEW.md` be read from the default branch?
5. A check keeps failing after three fix rounds. What should happen?

<details><summary>Answers</summary>

1. Because you stop being the one who checks every result; you define "done" and read the evidence, so your attention isn't the bottleneck.
2. Deterministic test suite / E2E (hard, run-the-real-thing) first, then the model reviewer (soft); a human is the final authority on judgment and irreversible steps but is the slowest and least consistent at catching routine bugs.
3. A judge that can fix things stops being a judge: it blurs the role and can silently paper over problems.
4. Otherwise the change being judged could rewrite the rules that judge it.
5. Stop iterating on the code; the plan or approach is probably wrong — escalate to a human or re-plan.
</details>

## 📌 Summary
- "Done" is a claim; demand evidence. Verification is what scales delegation.
- Hard gates first (tests, types, E2E), model reviewers on top, humans where judgment and irreversibility live.
- Builder ≠ verifier; checks out of the builder's reach; reviews tied to a commit.
- Three rounds, then re-plan. Reviews must converge.
- Repeated misses become rules — and rules get pruned.

➡️ Next: [Module 17 — Loop & Graph Engineering](../17-loop-and-graph-engineering/)
