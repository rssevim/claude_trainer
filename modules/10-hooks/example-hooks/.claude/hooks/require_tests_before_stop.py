#!/usr/bin/env python3
"""Stop hook: doesn't let Claude say "done" while the tests are failing.

Exit 2 + stderr → Claude doesn't stop; it reads stderr and keeps working.
(Alternative: write {"decision": "block", "reason": "..."} to stdout and exit 0.)

Loop protection (two layers):
  1) If `stop_hook_active` is true in the input (it's already continuing because of a Stop hook), don't block.
  2) Block at most MAX_ATTEMPTS times per session; after that, let it finish and warn.
     This way an unfixable test can't create an endless loop.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TEST_COMMAND = ["python3", "-m", "pytest", "-q", "-x", "--no-header"]
MAX_ATTEMPTS = 3


def main() -> int:
    data = json.load(sys.stdin)
    if data.get("stop_hook_active"):
        return 0

    counter = Path(tempfile.gettempdir()) / f"stop-hook-{data.get('session_id', 'none')}.count"
    attempts = int(counter.read_text()) if counter.exists() else 0
    if attempts >= MAX_ATTEMPTS:
        print(f"The tests weren't fixed in {MAX_ATTEMPTS} attempts; tell the user the situation clearly.", file=sys.stderr)
        return 0  # no blocking; just a warning

    try:
        result = subprocess.run(TEST_COMMAND, cwd=data.get("cwd") or ".",
                                capture_output=True, text=True, timeout=240)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return 0  # if there's no test infrastructure / it takes too long, don't block finishing

    if result.returncode not in (0, 5):  # 5 = pytest "no tests collected"
        counter.write_text(str(attempts + 1))
        print("The tests are failing; fix them before finishing:\n" + result.stdout[-2000:], file=sys.stderr)
        return 2

    counter.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
