# Module 08 — Skills (SKILL.md)

> **Level:** 🔵 Intermediate-Advanced · **Time:** ~4 hours · **Prerequisite:** Module 07

## 🎯 Learning objectives
- Understand what a skill is and the logic of **progressive disclosure**.
- Make a skill trigger at the right moment by writing a good `description`.
- Build skill packages that contain instructions + supporting files + scripts.
- Distinguish a skill from CLAUDE.md, subagents, hooks and MCP.

---

## 🧠 1. Concept: "A handbook that opens when needed"

Skill = a folder: `SKILL.md` (YAML frontmatter + instructions) + optional supporting files (reference docs, templates, scripts).

```
.claude/skills/
└── pr-description/
    ├── SKILL.md            ← frontmatter (name, description) + instructions
    ├── template.md         ← read when needed
    └── scripts/
        └── change_summary.py   ← executed; its content isn't loaded into the context
```

### 1.1 Progressive disclosure: three layers

| Layer | When does it enter the context? | Size |
|---|---|---|
| 1. `name` + `description` | **Always** (so Claude knows which skills exist) | ~one paragraph |
| 2. The `SKILL.md` body | When the skill is **triggered** | < 500 lines recommended |
| 3. Supporting files / script outputs | When SKILL.md points to them and **if needed** | unlimited |

This way hundreds of skills can be installed but the context only fills up with the ones in use. It's the packaged form of the **just-in-time** principle from Module 06.

### 1.2 Anatomy of a SKILL.md

```markdown
---
name: pr-description
description: Writes a PR description that follows the team standard from the changes on the current branch. Use it when the user asks for a PR description, PR text, or "prepare the PR".
allowed-tools: Bash(git diff:*), Bash(git log:*), Read
---

# Writing a PR description
1. Extract the changes with `git log main..HEAD --oneline` and `git diff main...HEAD --stat`.
2. ...
For the template, read [template.md](template.md).
```

Commonly used frontmatter fields (Claude Code):

| Field | Purpose |
|---|---|
| `name` | Skill name / slash command (`/pr-description`). Default: the folder name |
| `description` | **The most important field.** What it does + when to use it. Claude decides whether to trigger based on this |
| `allowed-tools` | Tools that can be used without approval while the skill is active |
| `disable-model-invocation: true` | Only the user can invoke it with `/name` (e.g. side-effecting jobs like deploys) |
| `user-invocable: false` | Hidden from the `/` menu; only Claude itself uses it |
| `context: fork` | Runs the skill in a separate subagent context |
| `model`, `effort` | Model/effort choice for the skill |

In the body you can take arguments with `$ARGUMENTS` (or `$0`, `$1`), and embed a command's output before the skill loads with `` !`command` ``. `${CLAUDE_SKILL_DIR}` is the path to the skill folder.

> 📝 The old `.claude/commands/*.md` slash commands have been merged with skills; they still work, but the skill format is recommended for new work.

### 1.3 Where does a skill live?

| Location | Scope |
|---|---|
| `~/.claude/skills/<name>/SKILL.md` | Personal, all projects |
| `.claude/skills/<name>/SKILL.md` | Project (shared with the repo) |
| `skills/<name>/SKILL.md` inside a plugin | Everyone who installs the plugin (`/plugin-name:skill-name`) |

Skills aren't specific to Claude Code: the same **Agent Skills** format is also used in the Claude apps, the Agent SDK and the Claude API (code execution + `container.skills`).

---

### 1.4 An open standard, and skills outside Claude Code

- **Agent Skills is an open format** (spec: [agentskills.io/specification](https://agentskills.io/specification)). The same `SKILL.md` folder works in Claude Code, the Claude apps, the Agent SDK and Managed Agents.
- **In the API:** attach skills with `container={"skills": [...]}` plus the `code_execution_20260521` tool; manage uploaded skills with `client.skills.*` (out of beta, no header). This is how Claude produces `.xlsx`/`.pptx`/`.docx` files through the API.
- **Read good skills before writing yours:** [anthropics/skills](https://github.com/anthropics/skills) has `mcp-builder`, `webapp-testing`, `doc-coauthoring`, the document skills (`docx`, `pdf`, `pptx`, `xlsx`) and `skill-creator`. [k12-teacher-skills](https://github.com/anthropics/k12-teacher-skills) is a rare example that ships **skills together with their eval rubrics** (see Module 14).

## 📍 2. When a skill, when something else?

| Situation | The right tool |
|---|---|
| "Must be known in every session" (build command, architecture) | CLAUDE.md |
| "A step-by-step, recurring procedure for specific jobs" (release notes, PR description, data report) | **Skill** |
| "Should run in its own context and bring back a summary" | Subagent (or a `context: fork` skill) |
| "Every time, without exception, deterministic" | Hook |
| "Connect to an external system" | MCP |

**Where skills shine:** Packaging the team's "how we do it" knowledge (tribal knowledge). E.g. "A presentation that follows the company brand guide", "The finance team's monthly report format", "Our migration procedure".

## ⚖️ 3. Advantages / pitfalls

| ✅ | ⚠️ |
|---|---|
| Fills the context only when needed | A bad `description` → never triggers, or triggers at the wrong moment |
| Scripts do deterministic work in code, spending no tokens | Scripts execute code: **don't install skills from untrusted sources** |
| Shareable, versionable | A very long SKILL.md → bloats the context when loaded |
| Gathers team knowledge in one place | Instructions go stale (they need maintenance) |

---

## 🪜 4. Step by step: writing a good skill

1. **Do it without a skill first.** Do the task with Claude by hand a few times. What do you find yourself explaining again each time? That's the skill's content.
2. **Write the `description`:** *what it does* + *when to use it* + the **trigger words** the user will use. ⚠️ A vague description like "helper skill" = a skill that never triggers.
3. **Write the body:** Numbered steps, checkpoints, a definition of "done". Don't write things Claude already knows; write what's **specific to your team**.
4. **Separate heavy content:** Put long references in separate files and link them from SKILL.md, saying when to read them.
5. **Move deterministic parts into scripts:** Format conversion, validation, computation → `scripts/`. The script's output enters the context, its code doesn't.
6. **Test it:** Try it both with an explicit call (`/name`) and with a natural request (let Claude find it). If it doesn't trigger, fix the `description`.
7. **Iterate:** Watch where Claude gets stuck while using the skill and update SKILL.md.

---

## 💻 5. Examples

> 🪟 **Windows:** The `data-report` skill calls `python3`; if `python3` doesn't exist on Windows, change it to `python` in `SKILL.md`. Details: [Windows setup guide](../../resources/windows-setup.md).

Two skills under [`example-skills/.claude/skills/`](example-skills/.claude/skills/):

| Skill | What it shows |
|---|---|
| [`commit-message`](example-skills/.claude/skills/commit-message/SKILL.md) | A minimal skill: frontmatter + steps + `allowed-tools` |
| [`data-report`](example-skills/.claude/skills/data-report/SKILL.md) | Progressive disclosure: a supporting reference file + a Python script + an argument |

To try them: `cd modules/08-skills/example-skills && claude` → "write a commit message for the latest changes" or `/data-report sample_sales.csv`.

---

## 🏋️ 6. Exercises

**🟢 E1 — Trigger test.** Change the `description` of the `commit-message` skill to "Commit helper." Say in natural language "commit these changes". Did it trigger? Enrich the description again and retry.

**🟡 E2 — A skill for your own team.** Turn a procedure you do often (e.g. "adding a new API endpoint", "writing a bug report") into a skill. It should contain at least one supporting file (a template/checklist).

<details><summary>Checklist</summary>

- [ ] The `description` contains what + when + trigger words
- [ ] The body contains numbered steps and a definition of "done"
- [ ] No general knowledge Claude already has
- [ ] Long content in a separate file, linked from SKILL.md
- [ ] `disable-model-invocation: true` if it has side effects
- [ ] Tested both with `/name` and with natural language
</details>

**🔴 E3 — A skill with scripts.** Add `scripts/draw_chart.py` to the `data-report` skill (it should produce a PNG with matplotlib). Update SKILL.md so that Claude first runs the statistics script, then the chart script, and links to the PNG in the report. Why do we draw the chart with a ready-made script instead of having Claude write the code?

<details><summary>Discussion</summary>
A ready-made script: deterministic, repeatable, tested, and spends no tokens (its code doesn't enter the context). Having Claude write the code each time is both expensive and produces a slightly different result every time.
</details>

---

## ✅ 7. Test yourself

1. What are the three layers of progressive disclosure?
2. Why might a skill never trigger?
3. Which frontmatter field would you use for a skill that deploys? Why?
4. Does the *code* of a script inside a skill enter the context?

<details><summary>Answers</summary>

1. Name+description (always) → the SKILL.md body (when triggered) → supporting files/script outputs (when needed).
2. The `description` is vague or doesn't match the user's language.
3. `disable-model-invocation: true` — so only the user deliberately starts a side-effecting job.
4. No, it's executed; only its output enters (unless Claude chooses to read it).
</details>

## 📌 Summary
- Skill = packaged expertise that loads when needed.
- The `description` is the trigger; put most of your effort into it.
- Heavy content goes in a separate file, deterministic work into a script.

➡️ Next: [Module 09 — Subagents](../09-subagents/)
