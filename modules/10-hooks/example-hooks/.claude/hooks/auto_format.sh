#!/usr/bin/env bash
# PostToolUse (Edit|Write) hook: automatically formats the edited Python file.
# Input is JSON on stdin; we parse it with python in case jq isn't installed.
set -u

file=$(python3 -c 'import json,sys; print((json.load(sys.stdin).get("tool_input") or {}).get("file_path",""))')

# Only .py files; the variable is always quoted (paths with spaces, injection)
if [[ "$file" == *.py && -f "$file" ]]; then
  if command -v ruff >/dev/null 2>&1; then
    ruff format --quiet "$file" && ruff check --fix --quiet "$file" || true
  fi
fi
exit 0
