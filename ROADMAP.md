# 🗺️ Roadmap: From Zero to Agentic Engineering Expert

This page shows what to study, in which order, and how to answer the question "have I passed this level?". Track your progress by turning the boxes into `[x]` in your own copy.

---

## Levels and competency criteria

### 🟢 Level 1 — Foundations (Modules 00-02) · ~1 week

**Goal:** Understand how Claude "thinks" and how to talk to it through the API.

- [ ] 00 — Mental model
- [ ] 01 — Prompt engineering
- [ ] 02 — Claude API

**Level exam (move on if you can do all of these):**
- [ ] I can write a script that extracts structured JSON from text, with schema validation.
- [ ] I can explain `effort`, `max_tokens` and `stop_reason` to someone else.
- [ ] I can try the same task with 3 different prompts and justify which one is better and why.
- [ ] I know why prompt caching is a "prefix" match and what breaks the cache.

### 🟡 Level 2 — Building agents (Modules 03-06) · ~2 weeks

**Goal:** Write, from scratch, an agent that uses tools, runs in a loop, and manages its context.

- [ ] 03 — Tool use
- [ ] 04 — Agent loop
- [ ] 05 — Workflow patterns
- [ ] 06 — Context engineering

**Level exam:**
- [ ] Without any framework, I can write a 3-tool agent loop in under 60 lines.
- [ ] Looking at a problem, I can make a reasoned call: "this is a single-call / workflow / agent job".
- [ ] I can diagnose why an agent got stuck in an infinite loop or stopped too early.
- [ ] I can name at least 3 ways to prevent context bloat in a long-running agent.

### 🔵 Level 3 — Claude Code mastery (Modules 07-11) · ~2 weeks

**Goal:** Turn Claude Code into a configured, safe, extended development environment for your team.

- [ ] 07 — Claude Code basics
- [ ] 08 — Skills
- [ ] 09 — Subagents
- [ ] 10 — Hooks
- [ ] 11 — MCP
- [ ] 19 — Plugins & marketplaces (added later, hence the number; study it after 11)

**Level exam:**
- [ ] I can write a good CLAUDE.md for a project (what goes in, what stays out).
- [ ] I can state the difference between a skill, subagent, hook, MCP server and slash command in one sentence each and pick the right one.
- [ ] I can write a hook that deterministically blocks a dangerous command.
- [ ] I can write my own MCP server and connect it to Claude Code.
- [ ] I can package my skills, agents, hooks and MCP server as a plugin, list it in a marketplace and roll it out to a team at project scope.

### 🔴 Level 4 — Expert (Modules 12-15 + capstone) · ~3 weeks

**Goal:** Design, measure and safely operate production-quality agent systems.

- [ ] 12 — Harness engineering
- [ ] 13 — Multi-agent
- [ ] 14 — Evals
- [ ] 15 — Security & production
- [ ] ★ Capstone project

**Level exam:**
- [ ] I can list the 7 responsibilities of a harness (loop, tools, permissions, context, state, observability, budget) and make a design decision for each.
- [ ] I can prove with an eval whether an agent change is an improvement or a regression.
- [ ] I can recognize the "lethal trifecta" (private data + untrusted content + external communication) and break it through architecture.
- [ ] I pass the capstone project with at least 80/100 on the rubric.

### 🟣 Level 5 — Autonomous systems (Modules 16-18) · ~3 weeks

**Goal:** Stop being the one who prompts and checks every step: make "done" provable, then let loops and graphs run the work while you review evidence.

- [ ] 16 — Verification engineering
- [ ] 17 — Loop & graph engineering
- [ ] 18 — Managed Agents

**Level exam:**
- [ ] I can give a project a `check.sh` gate, a `verify` skill and a read-only verifier subagent, and explain why the builder can't edit the tests.
- [ ] I can write a property test and a differential test, and say when each beats an example test.
- [ ] I can write a `/goal` condition the evaluator can actually judge, with a turn cap.
- [ ] I can launch a managed agent (environment + versioned agent + session), kick off a deliverable with an outcome rubric, and answer paused tool calls with a deny-by-default rule.
- [ ] My loops have success, budget and stall exits; I can name at least 4 loop pathologies.
- [ ] I can redraw a linear pipeline as a graph, cut its fake edges, and say which nodes should be code.
- [ ] For a given task I can pick an autonomy level and write the task contract that justifies it.

---

## 📅 Suggested 8-week schedule (~8-10 hours per week)

| Week | Study | Deliverable ("evidence") |
|---|---|---|
| 1 | 00, 01, 02 | `my-notes/week1.md` + JSON extractor script |
| 2 | 03, 04 | Your own hand-written agent loop |
| 3 | 05, 06 | A note comparing a workflow and an agent solving the same problem |
| 4 | 07, 08 | A CLAUDE.md for your own project + 1 skill |
| 5 | 09, 10, 11, 19 | 1 subagent + 1 hook + 1 MCP server, packaged as a plugin in your own marketplace |
| 6 | 12, 13 | Your mini harness with a permission system and a budget added |
| 7 | 14, 15 | A 20-case eval set + a security checklist |
| 8 | Capstone | Repo Assistant + eval report + presentation notes |

**Weeks 9-10 (Level 5):** Module 16 → a verification layer for your capstone repo (`check.sh` + `verify` skill + verifier). Module 17 → run one real task as a `/goal` loop, then build one diamond graph. Deliverable: a `STATE.md` from an unattended run + a short note on which autonomy level you'd trust it with.

**Week 11 (Level 5):** Module 18 → port one agent (the capstone or Module 17's scheduled task) to Managed Agents with an outcome rubric, a vault, a budget and an eval gate per version.

**Want to go faster?** If you already know Level 1, take the quiz in 00 directly; if you score 80%+, start from 03.

---

## 🧩 Concept map: what do I use when?

```
                     What's the task?
                         │
       ┌─────────────────┼────────────────────┐
  One step, clear     A few steps,          Steps not known in
  input/output        steps are known       advance, exploration needed
       │                 │                       │
  SINGLE API CALL     WORKFLOW               AGENT (loop + tools)
  (Modules 01-02)     (Module 05)            (Modules 03-04)
                                                 │
                          ┌──────────────────────┼─────────────────────────┐
                   Full control in          Coding work as             Let Anthropic host it
                   your own app             a developer                (sandbox + loop)
                          │                      │                         │
                  Messages API +           Claude Code /             Managed Agents
                  your own harness         Agent SDK                 (Modules 12, 18)
                  (Modules 04, 12)         (Modules 07-12)
```

Choosing an extension inside Claude Code:

| What you need | Use |
|---|---|
| Project rules/knowledge that apply in every session | **CLAUDE.md** |
| A repeated, step-by-step procedure / expertise package (loaded when needed) | **Skill** |
| A focused side task that shouldn't pollute the main context | **Subagent** |
| A deterministic "always / never" rule | **Hook** |
| Access to an external system (DB, API, SaaS) | **MCP server** |
| Packaging all of these and sharing them with the team | **Plugin** + marketplace (Module 19) |
| Rules that apply only to some folders/file types | **`.claude/rules/*.md`** with `paths:` (Module 07) |
| A way to prove a change works before "done" | **`verify` skill + `check.sh` + Stop hook** (Module 16) |
| Keep working until a measurable condition holds | **`/goal`** (Module 17) |
| Re-run a prompt on an interval / while you're away | **`/loop`**, cloud scheduled tasks (Module 17) |
| Dozens of agents in a repeatable, scripted orchestration | **Dynamic workflow** (Module 17) |

---

## 🔁 Reinforcement loop (apply it in every module)

1. **Read** (20 min) → write the concept in your own words in your notebook.
2. **Run** (20 min) → run the example, change a parameter, observe what changes.
3. **Break** (15 min) → break the example on purpose (wrong schema, missing tool_result...). Read the error message. Recognizing error messages is half of expertise.
4. **Exercise** (60+ min) → solve the 🟢 🟡 🔴 exercises in order.
5. **Quiz** (10 min) → answer without opening the answers.
6. **Spaced repetition** → re-read the module's "📌 Summary" section after 1 day, 1 week and 1 month.
