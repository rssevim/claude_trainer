#!/usr/bin/env bash
# Module 07 — Examples of using Claude Code in headless (-p) mode.
# Note: In headless mode there's nobody to ask for approval; keep permissions NARROW with --allowedTools.
set -euo pipefail

# 1) One-off question, plain-text output
claude -p "List the TODO and FIXME comments in this repo in file:line format"

# 2) Give the diff via stdin, get JSON output (for parsing in CI)
git diff origin/main...HEAD | claude -p \
  "Review this diff. Only report serious findings that could be bugs/security vulnerabilities. If there are no findings, write 'CLEAN'." \
  --output-format json > review.json

# Parse the result (requires jq): the .result field is the model's final answer
if ! jq -r '.result' review.json | grep -q "CLEAN"; then
  echo "⚠️ The review returned findings:"; jq -r '.result' review.json
  exit 1
fi

# 3) Automatic fixing with narrow permissions
claude -p "Fix the ruff errors and verify by running ruff again" \
  --allowedTools "Read,Edit,Bash(uv run ruff check:*)"
