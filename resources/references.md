# 🔗 References

> This field changes very fast. Before applying a piece of information, check the **current version of the official documentation**.

## Official documentation
- Claude Developer Platform (API, tools, models, caching, evals): https://platform.claude.com/docs
- Claude Code documentation: https://code.claude.com/docs
  - Hooks: https://code.claude.com/docs/en/hooks · Guide: https://code.claude.com/docs/en/hooks-guide
  - Skills: https://code.claude.com/docs/en/skills
  - Subagents: https://code.claude.com/docs/en/sub-agents
  - MCP: https://code.claude.com/docs/en/mcp
  - Agent SDK: https://code.claude.com/docs/en/agent-sdk/overview
- Model Context Protocol: https://modelcontextprotocol.io
- Python SDK: https://github.com/anthropics/anthropic-sdk-python
- Agent SDK (Python): https://github.com/anthropics/claude-agent-sdk-python · Demo agents: https://github.com/anthropics/claude-agent-sdk-demos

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
