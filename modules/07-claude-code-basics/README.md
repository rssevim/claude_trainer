# Module 07 — Claude Code Basics: Getting to Know a Harness from the Inside

> **Level:** 🔵 Intermediate-Advanced · **Time:** ~4 hours · **Prerequisite:** Modules 04, 06

## 🎯 Learning objectives
- See that Claude Code is an **agent harness** and the industrial version of the loop you wrote in Module 04.
- Write an effective **CLAUDE.md**.
- Use permission modes, permission rules and **plan mode** deliberately.
- Set up automation in headless mode (`claude -p`).
- Apply an effective Claude Code workflow (explore → plan → code → verify → commit).

---

## 🧠 1. Concept: Claude Code = model + harness

Compare Claude Code with `manual_loop.py` from Module 04:

| Your agent | Claude Code |
|---|---|
| 4 tools (list/read/write/run) | Read, Edit, Write, Bash, Glob, Grep, WebSearch, WebFetch, Agent (subagent), ... |
| The `safe_path` check | Permission system + sandbox + permission rules |
| Approval via `input()` | Permission prompts, permission modes |
| System prompt | Built-in system prompt + **CLAUDE.md** |
| Turn limit / budget | Automatic compaction, context management |
| — | Skills, subagents, hooks, MCP, plugins (Modules 08-11) |

After this module you'll see Claude Code not as a "magic box" but as a **configurable harness**.

### 1.1 Extension layers (the confusing part)

```
┌──────────────────────────── Claude Code ─────────────────────────────┐
│  CLAUDE.md       → persistent project knowledge loaded every session │
│  Skills          → procedure/expertise packages loaded when needed   │
│  Subagents       → helper agents that run in their own context       │
│  Hooks           → DETERMINISTIC code that runs on lifecycle events  │
│  MCP servers     → external tools and data sources                   │
│  Plugins         → a shareable package of all of the above           │
│  settings.json   → permissions, environment, hook definitions, model │
└──────────────────────────────────────────────────────────────────────┘
```

### 1.2 CLAUDE.md: the project's "onboarding document"

Claude Code automatically loads CLAUDE.md files at the start of a session: `~/.claude/CLAUDE.md` (personal, all projects), `CLAUDE.md` in the project root (shared with the team), `CLAUDE.md` in subfolders (when working in that folder). The `/init` command generates a starter CLAUDE.md from the existing codebase.

**Good CLAUDE.md content:**
- Frequently used commands (build, test, lint, running a single test).
- Code style and project-specific rules ("all API responses return a `Result` type").
- An architecture map: which folder does what, the critical files.
- Pitfalls: "if you change X, regenerate Y too", "the tests need Docker".
- Workflow rules: "run `make check` before committing".

**Bad CLAUDE.md content:**
- Things that can already be read from the code (a description of every function).
- Long procedures that are rarely needed → these should be a **skill**.
- Security rules that must be "always/never" → these should be a **hook** or a **permission rule** (CLAUDE.md is an instruction, not a guarantee).
- Outdated information (CLAUDE.md needs maintenance just like code).

> 💡 **Keep it short.** CLAUDE.md enters the context every session; every line has a cost. If deleting a line doesn't make Claude start making mistakes, that line was unnecessary. The docs' target is **under 200 lines per CLAUDE.md**: longer files consume more context *and reduce adherence*.

**The four memory layers — put each piece of knowledge in the layer that loads only when it's needed:**

| Layer | Who writes it | When it loads | For |
|---|---|---|---|
| `CLAUDE.md` (+ personal `CLAUDE.local.md`, gitignored) | You | Every session (subfolder files when Claude works there) | The map: commands, where things live, decisions, how to verify |
| `.claude/rules/*.md` with a `paths:` frontmatter | You | Only when Claude touches matching files | Rules for one folder or file type (e.g. `paths: ["src/api/**"]`) |
| Skills (`.claude/skills/*/SKILL.md`) | You | When invoked or relevant | Multi-step procedures (Module 08) |
| Auto memory (`~/.claude/projects/<project>/memory/`) | Claude | First 200 lines / 25 KB of `MEMORY.md` every session | Your corrections and preferences, learned automatically. Browse/toggle with `/memory` |

Facts that trip people up:
- CLAUDE.md is delivered **as a user message after the system prompt**, not inside it. Claude treats it as context, not enforced configuration — anything that must *never* happen belongs in a hook or deny rule.
- `@path` **imports organize, they don't save tokens**: imported files load at session start too. Wrap a path in backticks to mention it without importing it.
- Block-level `<!-- HTML comments -->` are stripped before injection: free notes for human maintainers.
- What belongs in CLAUDE.md, per the teams that use it most: **the exact verification commands**, misleading areas of the code, decisions that don't exist in the repo, and **anything you've corrected twice**.

### 1.3 Permissions and modes

- **Auto mode is now the default starting mode** for interactive terminal sessions in recent versions: a classifier reviews Claude's actions instead of per-action prompts. It's not a guarantee of safe behavior (neither is blindly approving prompts) — ask Claude to show you the command and output, or a screenshot, when it reports back.
- **Permission modes:** `default` (asks for risky operations), `acceptEdits` (auto-approves file edits), `plan` (only reads and plans), `auto` (automatic approval supervised by a classifier), `bypassPermissions` (approves everything — **only in an isolated sandbox**). Switch between modes with `Shift+Tab`.
- **Permission rules** (`settings.json`): `allow`, `ask`, `deny` lists; e.g. `"Bash(npm run test:*)"` allowed, `"Read(./.env)"` forbidden.
- **Settings hierarchy:** enterprise (managed) > command line > `.claude/settings.local.json` (personal, not committed) > `.claude/settings.json` (team) > `~/.claude/settings.json` (user).

### 1.4 Important commands and shortcuts

| Command | Purpose |
|---|---|
| `/init` | Generate a CLAUDE.md draft |
| `/clear` | Clear the context (always do it for a new task!) |
| `/compact [focus]` | Compact the conversation by summarizing it |
| `/context` | See what the context is filled with |
| `/agents`, `/hooks`, `/mcp`, `/permissions` | Manage the related configuration |
| `/model` | Choose a model |
| `Shift+Tab` | Change permission mode (including plan mode) |
| `Esc` / `Esc Esc` | Stop / go back in history |
| `@file` | Add a file to the context |
| `!command` | Run a shell command directly |
| `/rewind` | Roll code and conversation back to a checkpoint (shell side effects and most subagent edits aren't restored — git is your durable history) |
| `/memory` | See loaded memory files; browse/toggle auto memory |
| `/code-review` | Review your branch in a fresh-context subagent (Module 16) |
| `/goal`, `/loop` | Keep working toward a condition / re-run on an interval (Module 17) |
| `/advisor opus` | Let a stronger model advise at key decision points (Module 09) |

### 1.5 Headless mode: using Claude Code from a script

```bash
claude -p "List the TODO comments in this repo" --output-format json
git diff main | claude -p "Review this diff; only report serious bugs"
claude -p "Fix the lint errors" --allowedTools "Read,Edit,Bash(npm run lint:*)"
```

Ideal for CI/CD, pre-commit and batch jobs. Careful: in headless mode there's nobody to ask for approval; **keep permissions narrow**.

---

### 1.6 Plugins and marketplaces: sharing your setup

A **plugin** bundles commands, subagents, skills, hooks and MCP servers into one installable unit:

```
my-plugin/
├── .claude-plugin/plugin.json   # manifest: name (+ version, description)
├── skills/                      # Agent Skills (preferred over commands/)
├── agents/                      # subagents
├── hooks/                       # hooks.json + scripts
└── .mcp.json                    # MCP servers
```

- **Install:** `/plugin install <name>@claude-plugins-official`, or browse with `/plugin` → Discover. A team can list plugins in the project's `.claude/settings.json`.
- **Build and check:** `claude --plugin-dir ./my-plugin` loads it from source; `claude plugin validate` checks the structure.
- **Publish:** third-party plugins are submitted to Anthropic's directory for review. The `marketplace.json` in [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) is being reduced to Anthropic's own plugins, and the old community mirror repo is deprecated.
- ⚠️ **Trust:** a plugin runs code and MCP servers on your machine. Install only what you've read or trust, and pin what your team uses.

> 📦 **Deep dive:** [Module 19 — Plugins & marketplaces](../19-plugins/) builds a plugin from Modules 08-11, a marketplace, a team rollout and plugin evals.

**Plugins worth reading as examples** (all in claude-plugins-official): `example-plugin` (reference layout), `hookify` (turns rules into hooks, Module 10), `ralph-loop` (a Stop-hook loop, Module 17), `pr-review-toolkit`, `feature-dev`, `code-simplifier`, `skill-creator`. For non-coding roles, [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) shows plugins for sales, legal, finance and more.

### 1.7 Claude Code in CI: GitHub Actions

[claude-code-action](https://github.com/anthropics/claude-code-action) runs Claude Code on your own GitHub runner. Quickest setup: run `/install-github-app` inside `claude` (needs repo admin). v1 has two main inputs: `prompt` (what to do) and `claude_args` (any CLI flags, e.g. `--max-turns`, `--allowedTools`).

```yaml
- uses: anthropics/claude-code-action@v1
  with:
    anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
    track_progress: true
    prompt: |
      Review PR #${{ github.event.pull_request.number }} for bugs and missing tests.
      Comment only on problems you can point to in the diff.
```

The repo's `examples/` folder has ready workflows: PR review (also filtered by path or author), issue triage, CI-failure auto-fix. For security-only review there is [claude-code-security-review](https://github.com/anthropics/claude-code-security-review). To run Claude Code in a dev container, use the `claude-code` feature from [devcontainer-features](https://github.com/anthropics/devcontainer-features).

### 1.8 Small but useful (from the CHANGELOG)

- `AGENTS.md` is read as project instructions when a project has no `CLAUDE.md` (or beside it, by setting).
- `/btw` asks a side question without derailing the main task; `/diff` shows the session's uncommitted changes beside the transcript.
- `claude agents` lists and manages background sessions; Remote Control lets you continue a terminal session from the Claude app.

> 💡 Keep this list fresh: skim [the Claude Code CHANGELOG](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) once a month and update your cheat sheet.

## 📍 2. An effective workflow: Explore → Plan → Code → Verify → Commit

1. **Explore:** "First read the relevant files, don't write code yet." If needed, have a subagent do the research.
2. **Plan:** Ask for a plan in plan mode (`Shift+Tab`). For hard problems, ask it to think more deeply. *Read and correct* the plan. ⚠️ The most expensive mistakes come from a wrong plan.
3. **Code:** Implement the plan; ask it to verify as it goes step by step.
4. **Verify:** Tests, linter, type checking, (for UI) screenshots. **TDD works very well:** have it write the tests first, see them fail, then have it write the code.
5. **Commit / PR:** A descriptive commit and PR.

### Tips for better results
- **Be specific:** instead of "add tests", say "write a test for `foo.py` covering the edge case where the user is logged out; don't use mocks".
- **Give visuals:** Paste screenshots, design mockups.
- **Course-correct early:** If it's heading the wrong way, stop it immediately with `Esc`.
- **Two failed corrections → start fresh.** If you've corrected the same thing twice, the problem is upstream (prompt, context, scope). `/clear` and write a better prompt with what you learned; a third correction in a polluted context rarely works.
- **Make corrections compound.** Corrected something twice? Put it in CLAUDE.md or a skill so you never correct it again.
- **Review the plan like a design review.** For bigger tasks, have a second session critique the plan as a staff engineer would — the cheapest place to catch a wrong turn.
- **`/clear` when the task changes.** Leftovers from the old task spoil the new one.
- **Use a checklist:** For big jobs, have Claude create a Markdown checklist and progress by updating it.

---

## ⚖️ 3. Pitfalls

| Pitfall | Fix |
|---|---|
| Piling everything into CLAUDE.md | Keep it short; procedures go to skills, guarantees to hooks |
| 5 different tasks in one session | `/clear` or a new session per task |
| "Continue" without reading the plan | Read the plan, question it, correct it |
| Using `bypassPermissions` on your own machine | Only inside a container/VM |
| Committing `.claude/settings.local.json` | Personal settings; add it to `.gitignore` |

---

## 💻 4. Examples

> 🪟 **Windows:** `headless_examples.sh` is a bash script; run it in Git Bash or WSL. The `claude -p` commands also work in PowerShell. Details: [Windows setup guide](../../resources/windows-setup.md).

In the [`example-project/`](example-project/) folder:
- [`CLAUDE.md`](example-project/CLAUDE.md) — a well-structured example CLAUDE.md.
- [`.claude/settings.json`](example-project/.claude/settings.json) — an example of team permission rules.
- [`headless_examples.sh`](example-project/headless_examples.sh) — `claude -p` automation examples.

---

## 🏋️ 5. Exercises

**🟢 E1 — `/init` and pruning.** Run `/init` in one of your own projects. Compare the generated CLAUDE.md with the principles in the example file; delete at least 5 lines and add 3. What did you delete, and why?

**🟢 E2 — Reading `/context`.** After having it read a few files in a session, run `/context`. What's the biggest item in the context? Relate it to Module 06.

**🟡 E3 — Plan mode.** Have it plan a real feature request in plan mode first. Find at least one mistake/omission in the plan and have it implement the plan after you correct it. What would have happened if you'd skipped plan mode?

**🟡 E4 — Permission rules.** Adapt the example `settings.json` to your own project: put the test commands in `allow`, `git push` in `ask`, and reading `.env` in `deny`. Tell Claude to read `.env` and verify the rule works.

**🔴 E5 — Claude in CI.** Turn the diff review command in `headless_examples.sh` into a GitHub Actions workflow or a pre-push git hook. Parse the output JSON and make the process fail (exit 1) if there are serious findings. Then do the same with `anthropics/claude-code-action@v1` (section 1.7) and compare: what did the action give you for free, and what did you lose control of?

**🟡 E6 — Read a plugin.** Install `hookify` or `ralph-loop` from claude-plugins-official, open its folder and map every file to a layer in section 1.1. (Building your own plugin is Module 19.)

---

## ✅ 6. Test yourself

1. Why isn't writing "never run `rm -rf`" in CLAUDE.md enough?
2. In which case should a piece of knowledge be a skill instead of being in CLAUDE.md?
3. The difference between `settings.json` and `settings.local.json`?
4. Why should you `/clear` when starting a new task?

<details><summary>Answers</summary>

1. CLAUDE.md is an instruction; the model will very likely follow it, but it isn't guaranteed. A guarantee requires a `deny` permission rule or a PreToolUse hook.
2. When it's a long procedure/expertise needed only for specific tasks (so it doesn't fill up the context every session).
3. `settings.json` is shared with the team (committed); `settings.local.json` is personal.
4. The old task's context distracts the new task and increases cost (context rot).
</details>

## 📌 Summary
- Claude Code is a harness: tools + permissions + context management + extension points.
- CLAUDE.md should be short, current and project-specific.
- Explore → plan → code → verify → commit. Give it a way to verify.
- Headless mode is for automation; keep permissions narrow.

➡️ Next: [Module 08 — Skills](../08-skills/)
