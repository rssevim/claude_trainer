# Claude & Agentic Engineering Academy 🧭

From zero to expert: **prompt → API → tool use → agent loop → context engineering → Claude Code (CLAUDE.md, skills, subagents, hooks, MCP, plugins) → harness engineering → multi-agent → evals → security & production → verification → loop & graph engineering → Managed Agents.**

This repo is not a document you "read and move on from" — it's a **study program**. In each module you learn the concept, run a working example, reinforce it with exercises, and test yourself. At the end you build a **capstone project** that brings all the pieces together.

> Freshness note: This guide is current as of **December 2026**. The default model in the examples is `claude-opus-5-5` (Claude Opus 5.5). Model and API details change quickly; every module has an "outdated-knowledge traps" box. When in doubt, check the official docs: [platform.claude.com/docs](https://platform.claude.com/docs) and [code.claude.com/docs](https://code.claude.com/docs).

> 🇹🇷 A Turkish version of this guide lives at [rssevim/test_repo2](https://github.com/rssevim/test_repo2).

---

## 🗺️ Roadmap (summary)

```
LEVEL 1 — FOUNDATIONS       LEVEL 2 — BUILDING AGENTS      LEVEL 3 — CLAUDE CODE MASTERY       LEVEL 4 — EXPERT
┌──────────────────────┐    ┌────────────────────────┐     ┌──────────────────────────────┐    ┌───────────────────────────┐
│00 Mental model       │ →  │03 Tool use             │  →  │07 Claude Code basics         │ →  │12 Harness engineering     │
│01 Prompt engineering │    │04 Agent loop           │     │08 Skills (SKILL.md)          │    │13 Multi-agent systems     │
│02 Claude API         │    │05 Workflow patterns    │     │09 Subagents                  │    │14 Evals                   │
│                      │    │06 Context engineering  │     │10 Hooks                      │    │15 Security & production   │
│                      │    │                        │     │11 MCP                        │    │ ★ Capstone project        │
│                      │    │                        │     │19 Plugins & marketplaces     │    │                           │
└──────────────────────┘    └────────────────────────┘     └──────────────────────────────┘    └───────────────────────────┘
                                                                                                             │
                                                              LEVEL 5 — AUTONOMOUS SYSTEMS                   ▼
                                                              ┌──────────────────────────────────────────────────┐
                                                              │16 Verification engineering ("done" = proven)     │
                                                              │17 Loop & graph engineering, autonomy levels      │
                                                              │18 Managed Agents (hosted loop + sandbox)         │
                                                              └──────────────────────────────────────────────────┘
```

Detailed plan, weekly schedule and progress checklist: **[ROADMAP.md](ROADMAP.md)**

| # | Module | What you learn | Time |
|---|---|---|---|
| 00 | [Mental model](modules/00-mental-model/) | LLMs, tokens, the context window, model choice, what "agentic" means | 2 h |
| 01 | [Prompt engineering](modules/01-prompt-engineering/) | Clear instructions, XML structure, examples, roles, output format | 4 h |
| 02 | [Claude API](modules/02-claude-api/) | Messages API, streaming, effort/thinking, structured output, caching | 5 h |
| 03 | [Tool use](modules/03-tool-use/) | Defining tools, `tool_use`/`tool_result`, strict, parallel calls | 5 h |
| 04 | [Agent loop](modules/04-agent-loop/) | Manual loop, Tool Runner, stop conditions, error handling | 6 h |
| 05 | [Workflow patterns](modules/05-workflow-patterns/) | Chaining, routing, parallelization, orchestrator-workers, evaluator | 5 h |
| 06 | [Context engineering](modules/06-context-engineering/) | Context budget, compaction, context editing, memory, just-in-time | 5 h |
| 07 | [Claude Code basics](modules/07-claude-code-basics/) | CLAUDE.md, permissions, plan mode, headless `claude -p` | 4 h |
| 08 | [Skills](modules/08-skills/) | SKILL.md, progressive disclosure, skills with scripts | 4 h |
| 09 | [Subagents](modules/09-subagents/) | `.claude/agents/`, context isolation, tool restriction | 3 h |
| 10 | [Hooks](modules/10-hooks/) | PreToolUse/PostToolUse/Stop, blocking, auto-formatting | 4 h |
| 11 | [MCP](modules/11-mcp/) | MCP architecture, writing your own MCP server, `.mcp.json` | 5 h |
| 12 | [Harness engineering](modules/12-harness-engineering/) | Writing your own harness, Agent SDK, Managed Agents | 8 h |
| 13 | [Multi-agent](modules/13-multi-agent/) | Orchestrator-workers, fan-out/fan-in, when to go multi-agent | 5 h |
| 14 | [Evals](modules/14-evals/) | Eval sets, grader types, LLM-as-judge, regression | 6 h |
| 15 | [Security & production](modules/15-security-and-production/) | Prompt injection, permission model, sandboxing, cost, observability | 4 h |
| ★ | [Capstone project](capstone-project/) | A "Repo Assistant" that combines everything | 15-20 h |
| 16 | [Verification engineering](modules/16-verification/) | E2E/property/differential tests, builder ≠ verifier, `verify` skill, `REVIEW.md`, `/code-review` | 5 h |
| 17 | [Loop & graph engineering](modules/17-loop-and-graph-engineering/) | `/goal`, `/loop`, stop conditions, graphs (nodes/edges/state), dynamic workflows, autonomy levels | 8 h |
| 18 | [Managed Agents](modules/18-managed-agents/) | Agent/environment/session/events, outcomes, permission policies, vaults, budgets, versioning, scheduled deployments | 6 h |
| 19 | [Plugins & marketplaces](modules/19-plugins/) | Packaging skills/agents/hooks/MCP as a plugin, `marketplace.json`, install scopes, team rollout, versions, plugin evals (study after 11) | 4 h |

Supporting docs: [Windows setup](resources/windows-setup.md) · [Glossary](resources/glossary.md) · [Cheat sheet](resources/cheat-sheet.md) · [References](resources/references.md) · [Decision trees](resources/decision-trees.md)

---

## ⚙️ Setup (10 minutes)

### 🪟 Windows (PowerShell)

```powershell
git clone https://github.com/rssevim/claude_trainer.git claude-academy
cd claude-academy
python -m venv .venv
.venv\Scripts\Activate.ps1          # if this fails, first run: Set-ExecutionPolicy -Scope Process RemoteSigned
pip install -r requirements.txt

$env:PYTHONUTF8 = "1"               # for non-ASCII characters and emoji in output
$env:ANTHROPIC_API_KEY = "sk-ant-..."   # the API key from the Console

python modules\02-claude-api\examples\01_first_request.py   # "Hello" test
```

> On Windows, use `python` instead of the `python3` commands in this guide. For persistent environment variables, differences in the hook/MCP/skill examples, and common problems, see the **[Windows setup guide](resources/windows-setup.md)**.

### 🍎🐧 macOS / Linux (bash)

```bash
git clone https://github.com/rssevim/claude_trainer.git claude-academy
cd claude-academy
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Authentication (pick one):
ant auth login                      # Claude Console login via the browser
# or
export ANTHROPIC_API_KEY=sk-ant-... # the API key from the Console

python modules/02-claude-api/examples/01_first_request.py   # "Hello" test
```

Claude Code (for Module 07+): follow the installation instructions (Windows, macOS or Linux) at [code.claude.com/docs](https://code.claude.com/docs), then type `claude` in the repo root.

> 💸 **Cost warning:** The examples make real API calls. Opus 5.5 costs $4 input / $20 output per 1M tokens. Running all module examples typically costs a few dollars. For experiments you can switch to a cheaper model with the `CLAUDE_MODEL=claude-haiku-5-5` environment variable; every example reads it.

---

## 📚 How to work through each module

Every module follows the same skeleton, so you always know what to expect:

1. **🎯 Learning objectives** — what you'll be able to do when you finish.
2. **🧠 Concept** — an intuitive explanation + a diagram.
3. **📍 When / where to use it** — and just as important: **when not to**.
4. **⚖️ Pros, cons, pitfalls**.
5. **🪜 Step-by-step implementation** — with "⚠️ Watch out" notes at each step.
6. **💻 Working examples** — in the `examples/` folder.
7. **🏋️ Exercises** — 🟢 easy, 🟡 medium, 🔴 hard. Solutions/hints are inside `<details>`: try it yourself first!
8. **✅ Test yourself** — a short quiz.
9. **📌 Summary** — a one-page reminder.

### Learning principles (teacher's note)

- **Do it by hand first, then abstract.** Write the agent loop yourself first (Module 04), then use the Tool Runner and the Agent SDK. If you know what's underneath an abstraction, you won't get lost while debugging.
- **Start simple.** A principle Anthropic recommends too: if a single call is enough, don't build a workflow; if a workflow is enough, don't build an agent.
- **No improvement without measurement.** Even before Module 14, ask on every exercise: "how would I know it worked?"
- **Keep a notebook.** Create a `my-notes/` folder (it's gitignored) and for every module write down 3 things you learned + 1 thing you got stuck on.

---

## 🗂️ Repo structure

```
.
├── README.md                ← you are here
├── ROADMAP.md               ← levels, weekly plan, progress checklist
├── requirements.txt
├── modules/
│   ├── 00-mental-model/
│   ├── 01-prompt-engineering/
│   ├── ...                  ← each module: README.md + examples/ (+ .claude/ where needed)
│   ├── 15-security-and-production/
│   ├── 16-verification/
│   ├── 17-loop-and-graph-engineering/
│   ├── 18-managed-agents/
│   └── 19-plugins/
├── capstone-project/        ← spec, milestones, grading rubric, skeleton
└── resources/               ← glossary, cheat sheet, decision trees, reference list
```

Feel free to open an issue for contributions and corrections. Happy learning! 🚀
