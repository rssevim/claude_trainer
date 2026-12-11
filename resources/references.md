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

## Suggested learning method
1. While reading each post, note: "which module and which example in this repo does this map to?"
2. **Test** a claim from the post (e.g. "tool descriptions improve quality") with your own small eval.
3. Update this list once a month: new features, new model behaviors, deprecations.
