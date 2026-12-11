#!/usr/bin/env bash
# check.sh — the ONLY definition of "done" for this project.
# CLAUDE.md says: "Done means ./check.sh prints GATE: PASS. Paste the output."
# Adapt the commands to your stack; keep it fast enough to run on every Stop.
set -euo pipefail

echo "== typecheck";  mypy src/            # or: npm run typecheck
echo "== lint";       ruff check src/ tests/
echo "== tests";      pytest -q
# echo "== e2e";      npm run e2e -- --grep "checkout"   # the one flow that matters most

echo "GATE: PASS"
