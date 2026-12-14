#!/usr/bin/env python3
"""PreToolUse (Bash) hook: blocks destructive commands.

Input: JSON on stdin ({"tool_name": "Bash", "tool_input": {"command": "..."}, ...})
Exit 2 + stderr → the tool is blocked, stderr is shown to Claude as the reason.
Exit 0 → the normal permission flow continues.

WARNING: Regex-based blocking isn't flawless (indirect execution, aliases...).
Use it as a "seat belt", together with a sandbox and permission rules.
"""
import json
import re
import sys

FORBIDDEN_PATTERNS = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\b", "Recursive forced deletion (rm -rf) is forbidden."),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard destroys uncommitted work; use git stash first."),
    (r"\b(mkfs|dd\s+if=)", "Disk formatting/raw write commands are forbidden."),
    (r"\bDROP\s+(TABLE|DATABASE)\b", "DROP commands are forbidden; write a migration file."),
    (r"curl[^|]*\|\s*(ba)?sh", "Running something downloaded from the internet directly (curl | sh) is forbidden."),
    (r"\bchmod\s+-R\s+777\b", "chmod -R 777 creates a security hole."),
]


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # malformed input: don't make a blocking decision, normal flow
    command = (data.get("tool_input") or {}).get("command", "")
    for pattern, reason in FORBIDDEN_PATTERNS:
        if re.search(pattern, command, flags=re.IGNORECASE):
            print(f"Blocked: {reason} (command: {command[:120]})", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
