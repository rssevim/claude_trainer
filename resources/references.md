# 🔗 References

> This field changes very fast. Before applying a piece of information, check the **current version of the official documentation**.

## Official documentation
- Claude Developer Platform (API, tools, models, caching, evals): https://platform.claude.com/docs
- Claude Code documentation: https://code.claude.com/docs
  - Hooks: https://code.claude.com/docs/en/hooks · Guide: https://code.claude.com/docs/en/hooks-guide
  - Skills: https://code.claude.com/docs/en/skills
  - Subagents: https://code.claude.com/docs/en/sub-agents
  - MCP: https://code.claude.com/docs/en/mcp
  - Plugins: https://code.claude.com/docs/en/plugins/overview · Manifest: https://code.claude.com/docs/en/plugins-reference · Marketplaces: https://code.claude.com/docs/en/plugin-marketplaces · Evals: https://code.claude.com/docs/en/plugin-evals
  - Agent SDK: https://code.claude.com/docs/en/agent-sdk/overview
- Model Context Protocol: https://modelcontextprotocol.io
- Python SDK: https://github.com/anthropics/anthropic-sdk-python
- Agent SDK (Python): https://github.com/anthropics/claude-agent-sdk-python · Demo agents: https://github.com/anthropics/claude-agent-sdk-demos

## Anthropic GitHub repositories (map to modules)

All under [github.com/anthropics](https://github.com/anthropics). Most example repos say "reference implementation, not maintained": read them for patterns, don't depend on them.

| Repo | What's in it | Modules |
|---|---|---|
| [claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | Notebooks for every API feature: tool use, context engineering, multimodal, evals, observability, cost/latency, Agent SDK, Managed Agents | 02-06, 12-15, 18 |
| [skills](https://github.com/anthropics/skills) | Example Agent Skills, `skill-creator` (with an eval loop), and the `claude-api` skill (the most current API reference in skill form) | 02, 08, 14 |
| [claude-quickstarts](https://github.com/anthropics/claude-quickstarts) | Deployable starters: computer/browser use, autonomous coding, pr-review-crew, managed agents, customer support | 03, 12, 13, 15, 16, 18 |
| [claude-code](https://github.com/anthropics/claude-code) | CHANGELOG, settings/MDM examples, hook examples, built-in mods | 07, 10, 15 |
| [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Anthropic's own plugins (hookify, ralph-loop, pr-review-toolkit, feature-dev, plugin-dev...) | 07, 10, 17, 19 |
| [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | Role-based plugins (sales, legal, finance, data...) for Cowork and Claude Code | 07, 08, 19 |
| [claude-code-action](https://github.com/anthropics/claude-code-action) · [claude-code-security-review](https://github.com/anthropics/claude-code-security-review) | Claude Code in GitHub Actions; security-focused PR review | 07, 15 |
| [claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) · [-typescript](https://github.com/anthropics/claude-agent-sdk-typescript) · [-demos](https://github.com/anthropics/claude-agent-sdk-demos) · [agent-sdk-workshop](https://github.com/anthropics/agent-sdk-workshop) | The Agent SDK, its examples and a no-code workshop | 12 |
| [cwc-long-running-agents](https://github.com/anthropics/cwc-long-running-agents) | Default-FAIL contract, fresh-context evaluator and handoff hooks for long runs | 12, 16, 17 |
| [single-agent-loop-kit](https://github.com/anthropics/single-agent-loop-kit) | Measure → combine → fold subagents into one loop with skills, eval-gated | 13, 14 |
| [launch-your-agent](https://github.com/anthropics/launch-your-agent) · [cwc-workshops](https://github.com/anthropics/cwc-workshops) | Guided Managed Agents builds; workshops on model choice, memory, eval-driven development | 14, 18 |
| [oncall-kit](https://github.com/anthropics/oncall-kit) · [code-migration-kit-with-claude-code](https://github.com/anthropics/code-migration-kit-with-claude-code) | Full worked examples: an on-call agent with human gates; large-scale language migration with a "judge" first | 16, 17 |
| [defending-code-reference-harness](https://github.com/anthropics/defending-code-reference-harness) · [sandbox-runtime](https://github.com/anthropics/sandbox-runtime) · [honeytokens](https://github.com/anthropics/honeytokens) | Vulnerability-finding pipeline; OS-level sandbox; tripwire secrets via inference hooks | 15 |
| [claude-code-monitoring-guide](https://github.com/anthropics/claude-code-monitoring-guide) · [devcontainer-features](https://github.com/anthropics/devcontainer-features) | Telemetry/ROI stack for Claude Code; Claude Code in a dev container | 07, 15 |
| [claude-constitution](https://github.com/anthropics/claude-constitution) | The document describing Claude's values and behavior | 00, 01 |

⚠️ **Dated material:** [courses](https://github.com/anthropics/courses) is **archived** and [prompt-eng-interactive-tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial) dates from 2024. Their concepts are still useful, but they use patterns that now return 400 (prefill, `temperature`, `budget_tokens`). Read them next to Module 02's traps table.

## Anthropic engineering posts (anthropic.com/engineering and claude.com/blog)
The core posts each module builds on — you can find them by searching for their titles:
- **Building effective agents** — workflow vs agent, the 5 patterns, the simplicity principle (Modules 00, 04, 05)
- **Writing effective tools for agents** — ACI, tool design and tool evals (Module 03)
- **Effective context engineering for AI agents** — context rot, just-in-time, compaction, note-taking, subagents (Module 06)
- **Claude Code best practices** — explore/plan/code/commit, CLAUDE.md, headless (Module 07)
- **Equipping agents for the real world with Agent Skills** — skill design, progressive disclosure (Module 08)
- **Building agents with the Claude Agent SDK** — the agent loop, verification (Modules 04, 12)
- **Effective harnesses for long-running agents** — initializer session, progress file, feature list (Module 12)
- **How we built our multi-agent research system** — orchestrator-workers, delegation, cost (Module 13)
- **Demystifying evals for AI agents** — agent evals, grader types (Module 14)
- **Claude Code sandboxing** / prompt injection posts — isolation and defense in depth (Module 15)

## Community articles behind Modules 16-17 (December 2026 update)
Collected in the author's article archive and cross-checked against the official docs; where they disagreed, the docs won (e.g. `/loop` expiry is now 30 days; local `/code-review` now reads `REVIEW.md`).
- Addy Osmani — *How the Claude Code team thinks about verification*; *How the Claude Code team does code review*; *A practical guide to shipping with Claude Code* (Claude Ship); *Agentic Autonomy Levels*; *Your coding agents made you a manager*; *You're probably overprompting Claude*; *Critical thinking when agents do the work*; *Do you need a software factory?* (Modules 01, 07, 16, 17)
- rari — *Harness, Loop and Graph: The Enhanced Edition of Agent Engineering* (loop ladder, stop conditions, pathologies, harness decay) (Modules 12, 17)
- Livsun — *Prompt → Context → Harness → Loop → Graph: The 5 Levels of AI Engineering*; beamnxw — *The Four-Layer Agent Stack* and *A Reusable Harness Engineering Setup* (Module 17, 12)
- Hanako — *Loops and Graphs*; Shoopy — *Graph Engineering*; Codez — *Graph Engineering with Claude: 14-step roadmap*; Arcos — *Graph Engineering: 20 agents overnight* (Module 17)
- Trackmind — *The Harness Guide for Agents That Actually Ship* (task contract, map-not-manual, failure classification) (Modules 12, 17)
- Skunzu — *Model Routing: make Claude Code prove its work* (digger/builder/judge, advisor) (Module 09)
- mojesko — *Claude Second Brain 2.0* (four memory layers) (Module 07)

Official pages for these features: `/goal` https://code.claude.com/docs/en/goal · scheduling https://code.claude.com/docs/en/scheduled-tasks · dynamic workflows https://code.claude.com/docs/en/workflows · advisor https://code.claude.com/docs/en/advisor · memory https://code.claude.com/docs/en/memory · `/code-review` https://code.claude.com/docs/en/code-review-local · Claude Ship https://code.claude.com/docs/en/claude-ship

## Suggested learning method
1. While reading each post, note: "which module and which example in this repo does this map to?"
2. **Test** a claim from the post (e.g. "tool descriptions improve quality") with your own small eval.
3. Update this list once a month: new features, new model behaviors, deprecations.
