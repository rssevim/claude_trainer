# Module 19 — Plugins & Marketplaces: Package and Share Your Setup

> **Level:** 🔵 Claude Code mastery (study it right after Module 11; it is numbered 19 because it was added later) · **Time:** ~4 hours · **Prerequisite:** Modules 07-11

## 🎯 Learning objectives
- Explain what a plugin is, what it can bundle, and when a plugin beats a plain `.claude/` folder.
- Build a plugin from your own skill, subagent, hook and MCP server, with correct paths (`${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}`).
- Write a `marketplace.json`, add it, and install from it; explain the install id `plugin@marketplace`.
- Pick the right install scope (user / project / local / managed) and roll a plugin out to a team.
- Release versions safely, review a third-party plugin before installing it, and measure a plugin with evals.

---

## 🧠 1. Concept: a plugin is a portable `.claude/` folder

In Modules 08-11 everything lived in a project's `.claude/` folder: it works for **one repo** and **you**. The moment you want the same setup in ten repos, or for your whole team, copy-pasting breaks down. A **plugin** is a directory that Claude Code loads **as one unit**, so you can install it anywhere, version it and share it.

```
.claude/ (Modules 08-11)               my-plugin/ (this module)
├── skills/commit-message/   ──────►   ├── .claude-plugin/plugin.json   ← manifest (only file in here!)
├── agents/code-reviewer.md  ──────►   ├── skills/commit-message/SKILL.md
├── settings.json  "hooks"   ──────►   ├── agents/code-reviewer.md
├── hooks/*.py               ──────►   ├── hooks/hooks.json  +  scripts/*.py
└── (.mcp.json at repo root) ──────►   └── .mcp.json
```

A **marketplace** is a catalog (`.claude-plugin/marketplace.json`) that lists plugins and where to fetch each one. Users add a marketplace once, then install by name: `academy-toolkit@academy-plugins` = *plugin `academy-toolkit` from marketplace `academy-plugins`*.

### 1.1 What a plugin can contain

| Component | Default location | Module |
|---|---|---|
| Manifest | `.claude-plugin/plugin.json` (optional; only `name` is required inside it) | — |
| Skills | `skills/<name>/SKILL.md` | 08 |
| Commands (older form of skills) | `commands/*.md` | 07 |
| Subagents | `agents/*.md` | 09 |
| Hooks | `hooks/hooks.json` | 10 |
| MCP servers | `.mcp.json` | 11 |
| LSP servers (code intelligence) | `.lsp.json` | — |
| Output styles, themes, workflows, monitors | `output-styles/`, `themes/`, `workflows/`, `monitors/monitors.json` | 17 (workflows) |
| Executables on the Bash `PATH` | `bin/` | — |

⚠️ A `CLAUDE.md` at the plugin root is **not** loaded. Instructions that must reach Claude go in a skill.

### 1.2 Namespacing: why `/academy-toolkit:commit-message`

Every skill and agent is prefixed with the plugin name: skill `commit-message` in plugin `academy-toolkit` runs as `/academy-toolkit:commit-message`, the agent appears as `academy-toolkit:code-reviewer`. That is what lets two plugins both ship a `review` skill. **Hooks have no prefix**: if the same hook is in your settings *and* in a plugin, it runs twice.

### 1.3 Three path variables (the #1 source of plugin bugs)

| Variable | Points at | Use it for | Never |
|---|---|---|---|
| `${CLAUDE_PLUGIN_ROOT}` | the installed copy of the plugin | scripts, servers, config shipped with the plugin | write state here: it's replaced on every update |
| `${CLAUDE_PLUGIN_DATA}` | `~/.claude/plugins/data/<id>/`, survives updates | caches, `node_modules`, a server's data file | — |
| `${CLAUDE_PROJECT_DIR}` | the user's project root | project-local files | assume it is your plugin |

They resolve inside hook `command`/`args`, MCP and LSP `command`/`args`/`env`, and the Markdown body of skills, agents and commands. They are **not** set for commands Claude runs through the Bash tool. In shell-form hooks, quote them: `"${CLAUDE_PLUGIN_ROOT}"/scripts/x.py`.

### 1.4 Install scopes

| Scope | Written to | Who gets it |
|---|---|---|
| user (default) | `~/.claude/settings.json` → `enabledPlugins` | you, in every project |
| project | `.claude/settings.json` (commit it) | everyone in the repo (each still installs once per clone) |
| local | `.claude/settings.local.json` | you, in this repo only |
| managed | managed settings (admin) | the whole organization; users can't disable it |

Precedence: local > project > user, and managed beats everything.

### 1.5 Versions and updates

- Set `"version"` in `plugin.json` → users stay on that version until **you bump it**. Push new commits without a bump and nobody gets them.
- Omit `version` → users track your git commits.
- Don't set it in both `plugin.json` and the marketplace entry (`plugin.json` silently wins).
- Auto-update is **on** by default only for Anthropic's official marketplaces; for yours, a user (or an admin via managed settings) turns it on. Pin with `#ref` on `marketplace add`, or `ref`/`sha` on a plugin source.
- Changing a plugin's `name` breaks every install: use `displayName` for cosmetic changes, a `renames` map in `marketplace.json` for real ones.

---

## 📍 2. When (and when not) to make a plugin

| Situation | Choice |
|---|---|
| One repo, just you, still experimenting | Plain `.claude/` (Modules 08-11) |
| Same skills/hooks in several of your repos | Plugin, user scope (or `claude plugin init` → loads every session) |
| A team standard (review agent, safety hooks, internal MCP) | Plugin in a **private team marketplace** + project/managed scope |
| A few colleagues, one-off | Send the folder or a `.zip` (`claude --plugin-dir x.zip`) |
| For everyone | Submit to Anthropic's directory (reviewed; reaches claude.ai, Cowork and Claude Code) |
| Rules for a single project | CLAUDE.md / `.claude/rules/`, not a plugin |

**Don't** plugin-ize too early: package what has already proven useful in one repo. A plugin that nobody uses still costs context (its skill and agent descriptions load every session; `claude plugin details <name>` shows the "Always-on" tokens).

---

## ⚖️ 3. Pros, cons, pitfalls

**Pros:** one install instead of copy-paste; versioned releases; namespacing avoids collisions; teams and admins can require it; the same folder works on claude.ai and in Cowork (minus some components).

**Cons:** another thing to maintain and release; every enabled plugin adds always-on context; a plugin runs **code on your machine** (hooks, MCP servers, `bin/`).

| Pitfall | Fix |
|---|---|
| `skills/` placed inside `.claude-plugin/` → plugin loads, skills missing | Only `plugin.json` goes in `.claude-plugin/` |
| Absolute paths (`/Users/me/...`) in hooks or `.mcp.json` | `${CLAUDE_PLUGIN_ROOT}/...` |
| Server writes its data next to its script → data lost on update | Write to `${CLAUDE_PLUGIN_DATA}` |
| Pushed a fix, users don't get it | Bump `version` (or omit it and track commits) |
| Marketplace entry `name` ≠ `plugin.json` `name` | Keep them identical |
| `--plugin-dir` pointed at the marketplace root → nothing loads, no error | Point it at one plugin folder, or add the marketplace |
| Name starting with `claude-` / `anthropic-` | Reserved: `claude plugin validate` fails |
| `hooks.json` without the top-level `"hooks"` wrapper | Wrap the event map in `{"hooks": {...}}` |
| Same hook in settings and plugin after migrating | Delete the original from `.claude/settings.json` |

> ⚠️ **Outdated-knowledge traps:** Older posts say `plugin.json` is required and plugins live under `commands/`. Today the manifest is optional (only `name` is required when present), `skills/` is the preferred form, and plugins can also ship LSP servers, output styles, themes, monitors, workflows, `bin/` and evals. Old tutorials also tell you to submit to a community repo; third-party plugins now go to **Anthropic's directory** for review. Check [code.claude.com/docs/en/plugins/overview](https://code.claude.com/docs/en/plugins/overview) before you trust a blog post.

---

## 🪜 4. Step by step: from `.claude/` to a team marketplace

**Step 1 — Create the folder and manifest.**
```bash
mkdir -p my-plugin/.claude-plugin
cat > my-plugin/.claude-plugin/plugin.json <<'EOF'
{ "name": "my-plugin", "version": "0.1.0", "description": "My team's setup", "author": { "name": "Me" } }
EOF
```
⚠️ Kebab-case name, no `claude-` prefix. Shortcut: `claude plugin init my-tool --with skills` scaffolds a plugin in `~/.claude/skills/` that loads every session.

**Step 2 — Move components in.** `cp -r .claude/skills .claude/agents my-plugin/`. Move the `hooks` object from `.claude/settings.json` into `my-plugin/hooks/hooks.json` (same shape, wrapped in `"hooks"`), and replace `$CLAUDE_PROJECT_DIR/.claude/hooks/...` with `"${CLAUDE_PLUGIN_ROOT}"/scripts/...`.
⚠️ Then delete the originals, or skills appear twice and hooks run twice.

**Step 3 — Validate, then load for one session.**
```bash
claude plugin validate ./my-plugin          # add --strict in CI to fail on warnings
claude --plugin-dir ./my-plugin             # then: /my-plugin:<skill>, /plugin → Installed / Errors
```
Edited a file mid-session? `/reload-plugins`. MCP server not there? `/mcp`.

**Step 4 — Wrap it in a marketplace.**
```bash
mkdir -p my-marketplace/.claude-plugin my-marketplace/plugins && cp -r my-plugin my-marketplace/plugins/
# write my-marketplace/.claude-plugin/marketplace.json (name, owner, plugins[{name, source}])
claude plugin validate ./my-marketplace
claude plugin marketplace add ./my-marketplace
claude plugin install my-plugin@my-marketplace
claude plugin list && claude plugin details my-plugin
```

**Step 5 — Host it and share it with the team.** Push the marketplace to a (private) git repo. Teammates run `/plugin marketplace add your-org/your-marketplace`. To make it the repo's standard, commit this in `.claude/settings.json` (see [`example-project/`](example-project/)):
```json
{
  "extraKnownMarketplaces": { "academy-plugins": { "source": { "source": "github", "repo": "YOUR-ORG/academy-plugins" } } },
  "enabledPlugins": { "academy-toolkit@academy-plugins": true }
}
```
⚠️ This registers the marketplace (after the folder is trusted) and enables the plugin, but each teammate still runs `claude plugin install academy-toolkit@academy-plugins --scope project` once per clone. For a whole company, an admin puts the same keys in **managed settings**, and can lock sources down with `strictKnownMarketplaces`.

**Step 6 — Release.** Bump `version`, push, tell users to `/plugin marketplace update <name>` (or turn auto-update on). Gate releases with evals (Step 7).

**Step 7 — Measure it.** A plugin that loads is not a plugin that works. `claude plugin eval init` interviews you and writes cases under `evals/`; `claude plugin eval .` runs each case with and without the plugin (3 runs each by default) and reports the difference. In CI: `--threshold 0.8` makes the command exit 1 below that score. Same ideas as Module 14.

### 4.1 Using other people's plugins

```text
/plugin                                              # Discover / Installed / Marketplaces / Errors tabs
/plugin install commit-commands@claude-plugins-official
/plugin marketplace add your-org/plugins#v1.2.0      # pin a tag
claude plugin install deploy-helper --marketplace your-org/plugins   # add + install in one go
claude plugin disable | enable | uninstall <name>@<marketplace>
claude plugin update <name>@<marketplace>
```
Before installing anything outside the official marketplace: open the details pane (**Will install** lists every hook and MCP server), read the hooks and `bin/`, and pin a tag. Treat a plugin like any dependency that runs with your permissions (Module 15).

---

## 💻 5. Examples

```
19-plugins/
├── example-marketplace/                       ← a working marketplace you can add locally
│   ├── .claude-plugin/marketplace.json
│   └── plugins/academy-toolkit/               ← Modules 08-11 packaged as one plugin
│       ├── .claude-plugin/plugin.json
│       ├── README.md                          (what it does; the directory requires one)
│       ├── skills/commit-message/SKILL.md     (Module 08)
│       ├── agents/code-reviewer.md            (Module 09)
│       ├── hooks/hooks.json + scripts/block_dangerous_commands.py   (Module 10)
│       ├── .mcp.json + servers/task_server.py (Module 11, data in ${CLAUDE_PLUGIN_DATA})
│       └── evals/commit-message-format/       (a `claude plugin eval` case, Module 14)
├── example-project/.claude/settings.json      ← team rollout: extraKnownMarketplaces + enabledPlugins
└── examples/check_plugin.py                   ← an offline mini-validator to read and break
```

Try it (from this module's folder):
```bash
python3 examples/check_plugin.py example-marketplace      # no Claude Code needed
claude plugin validate ./example-marketplace
claude plugin marketplace add ./example-marketplace
claude plugin install academy-toolkit@academy-plugins
claude plugin details academy-toolkit                     # inventory + always-on token cost
claude                                                    # then: /academy-toolkit:commit-message
```
The MCP server needs `pip install -r requirements.txt` (the `mcp` package) and `python3` on `PATH`. Clean up with `claude plugin marketplace remove academy-plugins` (it also uninstalls the plugin).

> 🪟 **Windows:** if `python3` isn't on your `PATH`, change `python3` to `python` in `hooks/hooks.json` and `.mcp.json`. Paths from `${CLAUDE_PLUGIN_ROOT}` use forward slashes in shell-form hooks. See the [Windows setup guide](../../resources/windows-setup.md).

**Worth reading:** [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) (`example-plugin`, `plugin-dev`, `hookify`, `ralph-loop`, `feature-dev`, `code-review`) and [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins). With `plugin-dev` installed, `/plugin-dev:create-plugin` walks you through building one.

---

## 🏋️ 6. Exercises

**🟢 E1 — Install and inspect.** Add `example-marketplace` locally and install `academy-toolkit`. Run `claude plugin details academy-toolkit`. Which components count toward "Always-on" tokens and which don't? Then ask Claude to run `rm -rf build/` and confirm the plugin's hook blocks it.

**🟢 E2 — Break it on purpose.** In a copy of the marketplace, do one at a time and run both `check_plugin.py` and `claude plugin validate` after each: (a) move `skills/` into `.claude-plugin/`; (b) rename the plugin to `claude-toolkit`; (c) remove the `"hooks"` wrapper from `hooks.json`; (d) change the entry `source` to `../plugins/academy-toolkit`. Which errors does each tool catch, and which only show up at install time?

**🟡 E3 — Package your own setup.** Turn the `.claude/` work from your Modules 08-11 exercises into a plugin. Load it with `--plugin-dir`, confirm every skill appears as `/<plugin>:<skill>`, then remove the originals. Did any hook run twice before you removed them?

**🟡 E4 — Release a version.** Install your plugin from a git-hosted marketplace (a private repo of yours). Change a skill and push **without** bumping `version`: does `claude plugin update` pick it up? Now bump it. Explain the result in two sentences.

**🟡 E5 — Review before you trust.** Pick a third-party plugin you've never used. Without installing it, list every hook, MCP server and `bin/` executable it would run, which events/tools they match and which hosts they reach. Would you install it at user scope, project scope or not at all? Write down why (Module 15's lethal trifecta helps).

**🔴 E6 — Team rollout with a gate.** Build a private team marketplace with two plugins (one that depends on the other via `dependencies`), commit `extraKnownMarketplaces` + `enabledPlugins` into a project, and add a CI job that runs `claude plugin validate --strict` and `claude plugin eval . --threshold 0.8` on every PR to the marketplace. Write the admin's managed-settings JSON that would allow only `anthropics/claude-plugins-official` and your marketplace.

<details><summary>Hints</summary>

- **E2:** (b), (c) and (d) fail `claude plugin validate`. (a) **passes** it: the plugin loads, but its skills are silently missing, which you only notice in `claude plugin details` (no Skills row) or because `/academy-toolkit:commit-message` isn't there. `check_plugin.py` flags it, which is why a project-specific check next to the official one is worth having. A `source` path that simply doesn't exist also passes validation and only fails at `install` with `Source path does not exist`.
- **E4:** With a fixed `version`, users stay on the cached copy until the string changes. Omit `version` to track commits instead.
- **E6:** `strictKnownMarketplaces: [{ "source": "github", "repo": "anthropics/claude-plugins-official" }, { "source": "github", "repo": "your-org/your-marketplace" }]`, plus `extraKnownMarketplaces` entries to actually register both, and `disableSideloadFlags: true` if `--plugin-dir` must be blocked too.
</details>

---

## ✅ 7. Test yourself

1. Which file is the only one allowed inside `.claude-plugin/` of a plugin?
2. Your MCP server stores a SQLite file. Where should it live, and why not next to the server script?
3. In `academy-toolkit@academy-plugins`, what is each half, and which `name` field does each come from?
4. You committed `enabledPlugins` in `.claude/settings.json`. Why does a new teammate still see "isn't installed here"?
5. You pushed a bug fix but users still have the bug. Name the most likely cause.
6. Why is a plugin from an unknown marketplace a security decision, not a convenience one?

<details><summary>Answers</summary>

1. `plugin.json` (a marketplace root also keeps `marketplace.json` there). Every component goes at the plugin root.
2. In `${CLAUDE_PLUGIN_DATA}`: it survives updates. `${CLAUDE_PLUGIN_ROOT}` points at the installed version and is replaced when the plugin updates.
3. Plugin `academy-toolkit` (the marketplace entry's `name`, which should equal `plugin.json`'s `name`) from marketplace `academy-plugins` (the top-level `name` in `marketplace.json`).
4. `enabledPlugins` only enables; it doesn't download. Each teammate runs `claude plugin install <name>@<marketplace> --scope project` once per clone (after the marketplace is registered).
5. `version` was not bumped, so users stay on their cached copy (or auto-update is off for your marketplace).
6. Hooks, MCP servers and `bin/` run code with your user's permissions on your machine; a malicious or compromised plugin is a supply-chain attack.
</details>

## 📌 Summary
- Plugin = a portable `.claude/` folder: skills, agents, hooks, MCP/LSP servers and more, loaded as one namespaced unit.
- Only `plugin.json` goes in `.claude-plugin/`; use `${CLAUDE_PLUGIN_ROOT}` for shipped files and `${CLAUDE_PLUGIN_DATA}` for state.
- Marketplace = `marketplace.json` catalog; install id = `plugin@marketplace`.
- `validate` → `--plugin-dir` → marketplace → scope (user/project/local/managed) → version bumps → evals.
- A plugin runs code on your machine: read it, pin it, and let admins allowlist sources.

**Official docs:** [Plugins overview](https://code.claude.com/docs/en/plugins/overview) · [Create a plugin](https://code.claude.com/docs/en/plugins/create) · [Manifest reference](https://code.claude.com/docs/en/plugins-reference) · [Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces) · [Install and manage](https://code.claude.com/docs/en/plugins/install) · [For your organization](https://code.claude.com/docs/en/plugins/org) · [Plugin evals](https://code.claude.com/docs/en/plugin-evals)

⬅️ Previous: [Module 11 — MCP](../11-mcp/) · ➡️ Next: [Module 12 — Harness engineering](../12-harness-engineering/) · [ROADMAP](../../ROADMAP.md)
