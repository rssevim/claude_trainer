# 🪟 Windows Setup Guide (PowerShell)

The commands in this guide are written in macOS/Linux (bash) syntax. This page explains how to do the same steps on Windows with **PowerShell**, and the differences you'll run into in the modules.

> 💡 The most trouble-free alternative: **WSL** (Windows Subsystem for Linux). If you install Ubuntu with `wsl --install`, you can use the bash commands in the guide as-is. The steps below are for native Windows (PowerShell).

---

## 1. Prerequisites

1. **Python 3.10+** — [python.org](https://www.python.org/downloads/) or `winget install Python.Python.3.13`. During installation, tick the **"Add python.exe to PATH"** box.
2. **Git for Windows** — `winget install Git.Git`. It also installs Git Bash, which Claude Code and the hook scripts need.
3. **Claude Code** (Module 07+) — follow the Windows installation instructions at [code.claude.com/docs](https://code.claude.com/docs).

Check:
```powershell
python --version   # or: py --version
git --version
```

> ⚠️ On Windows the command is usually **`python`** (or `py`), not `python3`. Wherever you see `python3` in the guide, type `python`.

---

## 2. Set up the repo

```powershell
git clone https://github.com/rssevim/claude_trainer.git claude-academy
cd claude-academy

python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell refuses to run `Activate.ps1` (execution policy error), allow it for this window only and try again:
```powershell
Set-ExecutionPolicy -Scope Process RemoteSigned
.venv\Scripts\Activate.ps1
```

## 3. UTF-8 for non-ASCII characters and emoji (important!)

The Windows console and Python may not use UTF-8 by default; the emoji and special characters in the example output can raise `UnicodeEncodeError` or show up garbled. Put Python into UTF-8 mode:

```powershell
$env:PYTHONUTF8 = "1"                                     # this window only
[Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "User")   # persistent (applies to new windows)
```

## 4. Authentication (API key)

Get an API key from the [Claude Console](https://platform.claude.com/), then:

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."                     # this window only
```

To make it persistent (be careful not to print the key to the screen/history):
```powershell
[Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "sk-ant-...", "User")
```
Then open a **new PowerShell window**.

> ⚠️ Never write the key into code, a `README`, or any committed file.

## 5. First test

```powershell
python modules\02-claude-api\examples\01_first_request.py
```

To try it with a cheaper model:
```powershell
$env:CLAUDE_MODEL = "claude-haiku-5-5"
```

---

## 6. Command equivalents (bash → PowerShell)

| bash (in the guide) | PowerShell |
|---|---|
| `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |
| `export NAME=value` | `$env:NAME = "value"` |
| `python3 file.py` | `python file.py` |
| `command; echo $?` (exit code) | `command; $LASTEXITCODE` |
| `echo '{"a":1}' \| python3 hook.py` | `'{"a":1}' \| python hook.py` |
| `ls`, `cat file` | `ls` / `Get-ChildItem`, `Get-Content file` |
| `rm -rf folder` | `Remove-Item -Recurse -Force folder` |
| Path separator `/` | `\` (Python and most tools also accept `/`) |

---

## 7. Windows notes per module

| Module | Note |
|---|---|
| 02-06, 12-14 | The Python examples run unchanged. Use `python` in commands. |
| 07 | `headless_examples.sh` is a bash script: run it in **Git Bash** or WSL (`bash headless_examples.sh`). The `claude -p ...` commands themselves also work in PowerShell. |
| 08 | The `data-report` skill calls `python3`. If `python3` doesn't exist on Windows, change the `python3`s in `SKILL.md` to `python` (both in the `allowed-tools` line and in step 1). |
| 10 | Hook commands are run by Claude Code in a shell; if Git for Windows is installed, that is usually **Git Bash**. Change the `python3` commands in `settings.json` to `python` if needed. Git Bash is required for the `.sh` hooks. To test hooks by hand: `'{"tool_name":"Bash","tool_input":{"command":"rm -rf /"}}' \| python .claude\hooks\block_dangerous_commands.py; $LASTEXITCODE` |
| 11 | When adding the MCP server, give the full path to Python: `claude mcp add tasks -- python C:\path\claude-academy\modules\11-mcp\examples\task_server.py`. To use the virtual environment's Python: `C:\path\claude-academy\.venv\Scripts\python.exe`. Also change `python3` in `.mcp.json` to `python`. |
| Capstone | `python -m pytest target_project -q` and `python assistant\harness.py "..."` work in PowerShell. |

---

## 8. Common problems

| Problem | Fix |
|---|---|
| The `python` command opens the Microsoft Store | Settings → Apps → Advanced app settings → **App execution aliases**: turn off the `python.exe` and `python3.exe` shortcuts. |
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| `UnicodeEncodeError` / garbled characters | `$env:PYTHONUTF8 = "1"` |
| `AuthenticationError` | Is `$env:ANTHROPIC_API_KEY` set in this window? Check with `echo $env:ANTHROPIC_API_KEY.Length` (don't print the key itself). |
| A hook doesn't run | Try `python` instead of `python3`; make sure Git Bash is installed for the `.sh` hooks; check the configuration with `/hooks`. |
