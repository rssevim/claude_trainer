#!/usr/bin/env bash
# SessionStart hook: plain text written to stdout is added to the session as CONTEXT.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Session context:"
  echo "- Active branch: $(git branch --show-current)"
  echo "- Last 5 commits:"
  git log --oneline -5 | sed 's/^/  /'
  changed=$(git status --porcelain | wc -l | tr -d ' ')
  echo "- Number of uncommitted changes: $changed"
fi
exit 0
