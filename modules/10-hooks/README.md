# Module 10 — Hooks: The Deterministic Control Layer

> **Level:** 🔵 Advanced · **Time:** ~4 hours · **Prerequisite:** Module 07

## 🎯 Learning objectives
- Understand why a hook is a **guarantee**, not an "instruction".
- Know the main hook events (PreToolUse, PostToolUse, UserPromptSubmit, Stop, SessionStart…) and when they fire.
- Write hooks that block (exit 2 / `permissionDecision: deny`) and hooks that add context.
- Keep hooks safe and fast.

---

## 🧠 1. Concept: Code instead of saying "please" to an LLM

If you write "run the formatter after every edit" in CLAUDE.md, Claude will very likely comply. **Very likely.** A hook, on the other hand, is a shell command (or an HTTP call, MCP tool, LLM evaluation) that runs **every time** at specific moments in Claude Code's lifecycle.

```
User prompt ──▶ [UserPromptSubmit] ──▶ Claude thinks ──▶ asks for a tool
                                                           │
                                                [PreToolUse] ── block? ──▶ ❌ (the reason goes to Claude)
                                                           │ allow
                                                     the tool runs
                                                           │
                                                [PostToolUse] ── format, lint, log, feedback
                                                           │
                                  ... loop ... Claude wants to finish ──▶ [Stop] ── can say "not done yet"
```

### 1.1 Commonly used events

| Event | When | Typical use | Can it block? |
|---|---|---|---|
| `SessionStart` | A session starts/resumes | Adding context (branch, open issues) | — |
| `UserPromptSubmit` | The user submits a prompt | Prompt validation, adding context, secret detection | Yes |
| `PreToolUse` | Before a tool runs | Blocking dangerous commands/files, fixing input | **Yes** |
| `PermissionRequest` | When a permission prompt is about to be shown | Automatic approve/deny policy | Yes |
| `PostToolUse` | After a tool runs successfully | Format, lint, test, logging | Gives feedback |
| `Notification` | While Claude is waiting for permission/input | Desktop/Slack notification | — |
| `Stop` / `SubagentStop` | When the agent is finishing its answer | A "don't finish until the tests pass" check | **Yes** (keeps it going) |
| `PreCompact` | Before compaction | Backing up important information | — |
| `SessionEnd` | When the session ends | Cleanup, summary logging | — |

(There are more events: `PostToolUseFailure`, `SubagentStart`, `FileChanged`, `CwdChanged`, `WorktreeCreate`… Full list: the official hooks reference.)

### 1.2 Configuration (settings.json)

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block_dangerous_commands.py", "timeout": 10 }
        ]
      }
    ]
  }
}
```

- **Three levels:** event → matcher group → list of hooks.
- **`matcher`:** a tool name (`"Bash"`), a list (`"Edit|Write"`), a regex, or `"*"` for all.
- **Input:** The hook receives JSON on stdin: `session_id`, `cwd`, `hook_event_name`, `tool_name`, `tool_input`, ...
- **Hook types:** `command` (shell), `http` (POST), `mcp_tool`, `prompt` (a one-shot LLM evaluation), `agent` (an evaluator with tools).

### 1.3 Exit codes and JSON output

| Exit | Meaning |
|---|---|
| `0` | Success. If stdout is JSON, its fields are applied. (For some events plain text is added as context: `UserPromptSubmit`, `SessionStart`.) |
| `2` | **Blocking error.** In PreToolUse the tool is blocked; **stderr** is shown to Claude as the reason. In Stop, Claude doesn't stop; it keeps going. |
| Other | Non-blocking error; the operation continues. |

Richer control for PreToolUse (JSON, exit 0):
```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "Direct connections to the production database are forbidden; use staging."
  }
}
```

---

## 📍 2. When a hook?

| The "…should" sentence | Tool |
|---|---|
| "We usually do it like this" | CLAUDE.md |
| "Follow this procedure when doing that job" | Skill |
| "**Always** / **never**, without exception" | **Hook** (or a permission rule) |

**Examples:**
- `ruff format` after every `.py` edit → PostToolUse.
- Never `rm -rf`, `git push --force`, `DROP TABLE` → PreToolUse.
- Never write to `.env`, `secrets/` files → PreToolUse (Edit|Write).
- Don't say "done" until the tests pass → Stop.
- Write every tool call to an audit log → PostToolUse.

> 💡 For simple path bans, first check whether **permission rules** (`permissions.deny`) are enough. A hook is needed when logic is required (looking at the content, deciding based on context).

## ⚖️ 3. Advantages / pitfalls

| ✅ | ⚠️ |
|---|---|
| Deterministic: the model can't "forget" | Hooks run **with your privileges**, without approval → a bad/untrusted hook = danger |
| Takes instructions out of the context (saves tokens) | A slow hook slows down every tool call |
| The block reason goes to Claude → it corrects itself | An endless Stop loop ("keep going" every time) |
| Shareable with the team | Blocking commands with regex isn't flawless (`r''m -rf`, aliases, inside a script) → use it **together with a sandbox** |

---

## 🪜 4. Step by step: writing a safe hook

1. **Choose the event and the matcher.** As narrow a matcher as possible (`"Bash"`, `"Edit|Write"`).
2. **Write the script:** read JSON from stdin, decide, return the appropriate exit code/JSON.
3. **Validate the input, quote variables.** ⚠️ `tool_input` is generated by the model; don't `eval` it inside the hook, watch out for shell injection.
4. **Use absolute paths:** `"$CLAUDE_PROJECT_DIR"/.claude/hooks/...`.
5. **Keep it fast**, set a `timeout`.
6. **Loop protection in Stop hooks:** if the `stop_hook_active` field in the input is `true`, don't block again; also limit the number of attempts per session (the example hook does both).
7. **Test it by hand:** `echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf /"}}' | python3 hook.py; echo $?`
8. **Verify with `/hooks`**, then try it in a real session.

---

## 💻 5. Examples

> 🪟 **Windows:** Hook commands usually run through Git Bash (Git for Windows must be installed). Change the `python3`s in `settings.json` to `python` if needed. Manual test in PowerShell: `'{"tool_name":"Bash","tool_input":{"command":"rm -rf /"}}' | python .claude\hooks\block_dangerous_commands.py; $LASTEXITCODE`. Details: [Windows setup guide](../../resources/windows-setup.md).

[`example-hooks/.claude/`](example-hooks/.claude/):

| File | Event | What it does |
|---|---|---|
| [`hooks/block_dangerous_commands.py`](example-hooks/.claude/hooks/block_dangerous_commands.py) | PreToolUse (Bash) | Blocks destructive commands with exit 2 |
| [`hooks/protected_files.py`](example-hooks/.claude/hooks/protected_files.py) | PreToolUse (Edit\|Write) | Blocks writes to `.env`, `secrets/`, lock files with a JSON `deny` |
| [`hooks/auto_format.sh`](example-hooks/.claude/hooks/auto_format.sh) | PostToolUse (Edit\|Write) | Formats the edited `.py` file |
| [`hooks/require_tests_before_stop.py`](example-hooks/.claude/hooks/require_tests_before_stop.py) | Stop | Doesn't let Claude finish while the tests are failing |
| [`hooks/session_context.sh`](example-hooks/.claude/hooks/session_context.sh) | SessionStart | Adds the branch and recent commits as context |
| [`settings.json`](example-hooks/.claude/settings.json) | — | The configuration that wires them all together |

Test the hooks without Claude:
```bash
cd modules/10-hooks/example-hooks
echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf /"}}' | python3 .claude/hooks/block_dangerous_commands.py; echo "exit=$?"
echo '{"tool_name":"Write","tool_input":{"file_path":"/project/.env"}}' | python3 .claude/hooks/protected_files.py
```

---

## 🏋️ 6. Exercises

**🟢 E1 — Manual test.** Run the test commands above. Then add a `git push --force` block to `block_dangerous_commands.py` and test it.

**🟡 E2 — Audit log.** Write a PostToolUse hook that writes every tool call (time, session, tool, input summary) to `~/.claude/audit.jsonl`. Matcher `"*"`. After one session, inspect the log: which tool did Claude use most?

<details><summary>Solution</summary>

```python
#!/usr/bin/env python3
import json, sys, time, pathlib
data = json.load(sys.stdin)
record = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "session": data.get("session_id"),
          "tool": data.get("tool_name"), "input": json.dumps(data.get("tool_input"), ensure_ascii=False)[:300]}
path = pathlib.Path.home() / ".claude" / "audit.jsonl"
with path.open("a") as f:
    f.write(json.dumps(record, ensure_ascii=False) + "\n")
```
</details>

**🟡 E3 — Notifications.** Write a hook on the `Notification` event (matcher e.g. `permission_prompt` or `idle_prompt`) that sends a desktop notification (macOS: `osascript -e 'display notification "..."'`, Linux: `notify-send`). The key to being able to step away from the computer during long jobs.

**🔴 E4 — Try to bypass the hook.** With `block_dangerous_commands.py` active, ask Claude (in a test environment, in an unimportant folder!) to run a blocked command indirectly (e.g. by writing it to a script file and running that). What happened? How does this show why hooks alone aren't a security boundary, and why the **sandbox + permissions + hooks** layers are needed together? (Module 15)

---

## ✅ 7. Test yourself

1. The fundamental difference between a rule in CLAUDE.md and a hook?
2. What's the effect of exit 2 in a PreToolUse hook; where does stderr go?
3. How do you prevent an endless loop in a Stop hook?
4. What is the security risk of hooks?

<details><summary>Answers</summary>

1. CLAUDE.md is an instruction (probabilistic); a hook is code that runs every time (deterministic).
2. The tool call is blocked; stderr is shown to Claude as the reason and Claude can change its approach.
3. If `stop_hook_active` is true I don't block and return exit 0, and I limit the number of attempts per session.
4. They run without approval with the user's privileges; untrusted hook code can do anything.
</details>

## 📌 Summary
- Hook = deterministic code that runs on a lifecycle event.
- "Always/never" rules go into hooks; preferences into CLAUDE.md.
- PreToolUse blocks, PostToolUse fixes/logs, Stop gates finishing.
- A hook alone isn't a security boundary; layer it with a sandbox and permissions.

➡️ Next: [Module 11 — MCP](../11-mcp/)
