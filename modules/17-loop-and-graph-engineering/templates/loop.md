<!-- .claude/loop.md — the default prompt for a bare `/loop` in this project.
     Edits take effect on the next iteration. Keep it short (content past 25,000 bytes is truncated). -->

Read STATE.md first.

1. If the current branch's PR has red CI: pull the failing job log, classify the failure
   (flake / bug / dependency / infra), and push a minimal fix for bugs only. Never edit tests to get green.
2. If new review comments arrived: address each one or reply with a reason. Escalate design debates to me.
3. If the same check failed on three consecutive iterations: stop fixing, write what you tried
   to STATE.md and tell me.
4. If everything is green and quiet: say so in one line and do nothing else.

Always update STATE.md before the iteration ends.
