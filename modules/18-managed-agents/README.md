# Module 18 — Managed Agents: Let Anthropic Run the Loop and the Sandbox

> **Level:** 🟣 Autonomous systems · **Time:** ~6 hours · **Prerequisite:** Modules 04, 12, 14, 16

## 🎯 Learning objectives
- Explain what Managed Agents adds on top of the Messages API, the Agent SDK and Claude Code, and when it is the right harness.
- Use the four core objects: **agent** (versioned config), **environment** (sandbox template), **session** (one run), **events** (the stream you read and answer).
- Kick off a one-deliverable job with an **outcome** (a rubric the harness grades against) instead of a chat message.
- Keep secrets out of the sandbox with **vaults**, cap spend with **budgets**, and decide which tool calls need a human with **permission policies**.
- Grow an agent into production: versioning and rollback, scheduled deployments, memory, multi-agent workflows, observability.

---

## 🧠 1. Concept: the harness becomes a service

In Module 12 you saw four ways to build an agent. Managed Agents is the one where **Anthropic supplies both the harness and the deployment**:

| | You write | Who runs the loop | Where tools run |
|---|---|---|---|
| Messages API + manual loop | the loop, the tools | you | your infra |
| Agent SDK | a prompt + options | the SDK, in your process | your infra |
| **Managed Agents** | agent config + your custom tool results | **Anthropic** | **a per-session container Anthropic hosts** |

What you get "for free": a sandbox per session (bash, files, code execution), session state that survives your process restarting, a trace UI in the Console, versioned agent configs, and server-side features (outcomes, budgets, memory stores, scheduled deployments, multi-agent workflows).

What you give up: some control (you shape behavior through config, not by editing the loop), and it is a **beta** surface whose shapes still move. Pin versions and keep an eval (Module 14).

### 1.1 The four objects

```
Agent (create once, versioned)      model, system prompt, tools, skills, MCP servers
   │
Environment (create once)           container template: networking (limited / unrestricted), packages
   │
Session (one per run)  ───────────  a container + the loop running against it
   │
Events (stream)                     agent.message · agent.tool_use · agent.custom_tool_use
                                    session.status_idle · session.status_terminated · ...
                                    you send: user.message · user.define_outcome
                                              user.custom_tool_result · user.tool_confirmation
```

- **Control plane vs data plane.** Agents and environments are long-lived: keep them as version-controlled files and sync them with the `ant` CLI (`ant apply`). Your application only creates **sessions** with a stored agent ID. Never call `agents.create()` in the request path.
- **Stream first.** Open the event stream *before* you send the kickoff; the stream only delivers events that happen after it opens.
- **Custom tools still run on your side.** When the agent calls one, the session goes idle with `agent.custom_tool_use`; you run it and send `user.custom_tool_result`.

### 1.2 Outcomes: "done" defined by a rubric

When a session's job is **one checkable deliverable** (a report, a PR, a dataset), kick it off with `user.define_outcome` plus a rubric of 5-10 concrete, independently gradeable criteria. The harness grades each iteration against the rubric and the agent revises until it passes or hits `max_iterations`. This is Module 16's "builder ≠ verifier" built into the platform.

Chat-like agents (Q&A, support) kick off with `user.message` instead; don't bolt a grader onto every answer.

### 1.3 Safety and cost controls

| Control | What it does | Module link |
|---|---|---|
| **Permission policy** per tool: `always_allow`, `always_ask`, `auto` | `auto` lets the server evaluate calls: run, deny as high-risk, or pause for you (`evaluated_permission == "ask"`). Unattended → answer `deny`, never blanket `allow` | 10, 15 |
| **Networking** `limited` + `allowed_hosts` | The sandbox (and web tools) reach only listed hosts. `unrestricted` opens everything: offer it, don't default to it | 15 |
| **Vaults** | Credentials stored by Anthropic and substituted at egress, so the sandbox only holds a placeholder | 15 |
| **Budgets** | Cap what a session can spend | 12, 17 |
| **Web tools off by default** | Turn `web_search` / `web_fetch` on only when the job needs the web | 15 |

### 1.4 Growing into production

- **Versioning and rollback:** every agent update is a new version; sessions pin one. Roll back by pointing at the previous version, and gate each new version with an eval.
- **Scheduled deployments:** fire sessions on a cron cadence, with per-run records and pause/archive controls (Module 17's scheduled graph, hosted).
- **Memory stores:** persist what an agent learns about a user or project across sessions.
- **Multi-agent:** a coordinator with subagents, or dynamic workflows for fan-out work. Start with one agent; add a cheaper worker (Haiku 5.5 / Sonnet 5.5) for reading-heavy sub-tasks only when the eval says it helps (Module 13).
- **Observability:** every session has a trace in the Console; export spans with OpenTelemetry (Module 15).

---

## 📍 2. When Managed Agents?

| Situation | Pick |
|---|---|
| A coding agent on your laptop or in CI | Claude Code / Agent SDK |
| Your own app needs a long-running, file-and-shell agent, and you don't want to host sandboxes | **Managed Agents** |
| You need full control of every turn (custom logging, conditional execution, human approval per step) | Messages API + your own loop |
| The task is a single call or a fixed workflow | Not an agent at all (Modules 02, 05) |
| Data must stay in your cloud account | Check platform availability first (e.g. Bedrock runs it in your AWS account; not every platform supports it) |

---

## ⚖️ 3. Pitfalls

- **Creating the agent on every request.** You end up with thousands of agent versions and no rollback story. Create once, store the ID.
- **Sending the kickoff before opening the stream.** You miss the first events and your loop hangs.
- **Breaking out of the loop on any `session.status_idle`.** `requires_action` means the session is waiting on *you* (a custom tool result or a confirmation); keep streaming.
- **`unrestricted` networking "to make it work".** It opens the whole sandbox, not just the web tools. List the hosts instead.
- **Putting secrets in the system prompt or files.** Use vaults.
- **A rubric that can't be graded** ("the report is good"). Write criteria a separate grader can check from the files alone.

---

## 🪜 4. Step by step: your first managed agent

1. Write down the job in one sentence and decide: one deliverable (→ outcome) or a conversation (→ message)?
2. Create an **environment** with `limited` networking; list only the hosts the job needs.
3. Create the **agent**: model, short system prompt, the agent toolset with web tools off, permission policy `auto`.
4. Start a **session**, open the stream, send the kickoff.
5. Handle the events: print messages, answer custom tools, answer paused calls with an explicit rule.
6. Open the trace in the Console and read what the agent actually did.
7. Turn the rubric into an eval (Module 14) before you change the prompt or model; ship each change as a new agent version.

---

## 💻 5. Examples

| File | What it shows |
|---|---|
| [`examples/managed_agent_quickstart.py`](examples/managed_agent_quickstart.py) | Environment + versioned agent (created once, IDs cached), a session kicked off with an outcome, the event loop, a deny-by-default confirmation policy |

**Anthropic material to work through, in this order:**

1. [Managed Agents tutorial: iterate on a failing test suite](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_iterate_fix_failing_tests.ipynb)
2. [Production setup](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_operate_in_production.ipynb) and [prompt versioning and rollback](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_prompt_versioning_and_rollback.ipynb)
3. [Outcomes: agents that verify their own work](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_verify_with_outcome_grader.ipynb)
4. [Budgets](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_cap_session_spend.ipynb) · [Advisor](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_consult_an_advisor.ipynb) · [Skills from a repo](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_use_skills_from_a_repo.ipynb) · [Data residency](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_pin_inference_geo.ipynb)
5. [Remember your users](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_remember_user_preferences.ipynb) (memory)
6. [Coordinate a specialist team](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_coordinate_specialist_team.ipynb) · [Plan big, execute small](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_plan_big_execute_small.ipynb) · [Dreaming with a dynamic workflow](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_dreaming_with_a_dynamic_workflow.ipynb)
7. [Review your agents' sessions for security issues](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_agent_security_review.ipynb) · [Code review with Managed Agents](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_review_pull_requests.ipynb)

**Guided projects:**
- [launch-your-agent](https://github.com/anthropics/launch-your-agent): a Claude Code skill that interviews you, launches a managed agent in your own account, grades it, iterates and (if the task recurs) schedules it. Its `cma-primitives.md` is a compact map of every primitive.
- [cwc-workshops](https://github.com/anthropics/cwc-workshops): `ship-your-first-managed-agent`, `agents-that-remember`, `eval-driven-agent-development`, `agent-decomposition`, `production-ready-agent`, `research-desk`.
- [claude-quickstarts/managed-agents](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents).

---

## 🏋️ 6. Exercises

**🟢 E1 — Run and read the trace.** Run `managed_agent_quickstart.py`. Open the session trace. How many outcome iterations did it take? Which rubric line failed first?

**🟢 E2 — Break the loop on purpose.** Change the loop to `break` on every `session.status_idle`. Add a custom tool to the agent and ask for something that needs it. What happens, and why is `requires_action` different?

**🟡 E3 — A gradeable rubric.** Take a deliverable from your own work (a weekly report, a migration note). Write a 6-criterion rubric where every line can be checked from the output files alone. Swap rubrics with someone (or a fresh Claude session) and see which lines they couldn't grade.

**🟡 E4 — Version and roll back.** Update the agent's system prompt (a new version), run the same outcome on both versions three times each, and compare iterations and cost. Which version would you ship? Roll back the other.

**🔴 E5 — Port your capstone.** Move the capstone's Repo Assistant (or Module 17's scheduled task) to Managed Agents: environment with only the hosts it needs, a vault for its token, a budget, a scheduled deployment, and an eval gate before each new version. Write down what you no longer had to build compared to Module 12's mini harness, and what you lost.

<details><summary>Hint for E2</summary>
A custom tool call makes the session idle with stop reason <code>requires_action</code>: the agent is waiting for your <code>user.custom_tool_result</code>. If you break out of the stream there, nobody answers and the session sits idle until it times out.
</details>

---

## ✅ 7. Test yourself

1. What is the difference between the Agent SDK and Managed Agents in one sentence?
2. Why should `agents.create()` not run in your request path?
3. When do you kick off with `user.define_outcome` instead of `user.message`?
4. What does `evaluated_permission == "ask"` mean, and what should an unattended run answer?
5. Why is `unrestricted` networking riskier than it sounds?

<details><summary>Answers</summary>

1. Both give you a ready-made harness, but with the Agent SDK you host the loop and the tools; with Managed Agents Anthropic runs the loop and a per-session sandbox.
2. Agents are persistent, versioned configs: creating one per request loses version history and rollback, and adds latency. Create once (ideally via `ant apply`) and store the ID.
3. When the session produces one checkable deliverable; outcomes grade it against your rubric and the agent iterates until it passes.
4. The server paused that call for a human decision (`always_ask`, or `auto` with no determination). Unattended runs should answer `deny` (or follow an explicit rule), never `allow` everything.
5. It gives the whole sandbox full egress, not just the web tools, so injected instructions can exfiltrate whatever the sandbox holds.
</details>

## 📌 Summary
- Managed Agents = Anthropic hosts the loop **and** a sandbox per session; you configure, it runs.
- Agent and environment once (control plane), session per run (data plane), stream first.
- One deliverable → outcome + rubric; conversation → message.
- Permission policies, limited networking, vaults and budgets are your safety rails; deny by default when no one is watching.
- Ship changes as agent versions behind an eval.

⬅️ Back to: [ROADMAP](../../ROADMAP.md)
