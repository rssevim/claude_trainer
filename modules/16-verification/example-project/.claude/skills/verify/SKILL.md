---
name: verify
description: Run the app and exercise a change end to end. Use before committing and before saying a task is done.
---

# Verify a change end to end

1. Run the cheap checks first: `./check.sh`. If it doesn't print `GATE: PASS`, stop and fix that first.
2. Start the stack: `make dev` (API on port 8000).
3. Wait until `curl -fsS localhost:8000/healthz` returns 200 (give up after 60 seconds and report it).
4. Sign in with the seeded test account from `fixtures/users.json`.
5. Exercise the flow the change touches, end to end (browser, API calls, or CLI), and take a screenshot or save the response.
6. Report: the exact commands you ran, what you saw (output / screenshot path), and anything that broke.
   Never report success without these. If something failed, say what failed and do not say "done".

<!-- Tune this file until 5 runs in a row behave the same. People ignore verification they don't trust. -->
