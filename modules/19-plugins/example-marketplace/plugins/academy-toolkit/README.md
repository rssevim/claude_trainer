# academy-toolkit

Modules 08-11 of the Claude & Agentic Engineering Academy, packaged as one plugin (Module 19).

| Component | Name | What it does |
|---|---|---|
| Skill | `/academy-toolkit:commit-message` | Writes a Conventional Commits message from staged changes, commits only after approval |
| Subagent | `academy-toolkit:code-reviewer` | Read-only review of the current diff |
| Hook | `PreToolUse` on `Bash` | Blocks `rm -rf`, `git reset --hard`, `curl \| sh` and similar commands |
| MCP server | `tasks` | A small task list; data is kept in `${CLAUDE_PLUGIN_DATA}/tasks.json` |

Requirements: `python3` on `PATH`, and the `mcp` Python package for the `tasks` server.
