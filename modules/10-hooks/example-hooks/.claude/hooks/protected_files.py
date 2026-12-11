#!/usr/bin/env python3
"""PreToolUse (Edit|Write) hook: blocks writes to protected files with a JSON 'deny' decision.

An example of structured JSON output instead of exit 2: permissionDecision = "deny".
"""
import json
import sys
from fnmatch import fnmatch
from pathlib import PurePath

PROTECTED = [".env", ".env.*", "*.pem", "*.key", "package-lock.json", "uv.lock", "poetry.lock"]
PROTECTED_DIRS = {"secrets", ".git"}


def protection_reason(path: str) -> str | None:
    p = PurePath(path)
    if any(part in PROTECTED_DIRS for part in p.parts):
        return f"'{path}' is in a protected folder."
    if any(fnmatch(p.name, pattern) for pattern in PROTECTED):
        if p.name.endswith((".lock", "-lock.json")):
            return f"'{p.name}' isn't edited by hand; update it with the package manager command."
        return f"'{p.name}' may contain secrets; Claude can't write to this file."
    return None


def main() -> int:
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path", "")
    reason = protection_reason(path) if path else None
    if reason:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }
        }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
