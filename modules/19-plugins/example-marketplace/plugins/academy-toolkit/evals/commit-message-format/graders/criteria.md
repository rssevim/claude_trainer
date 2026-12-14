---
type: llm
---

PASS if the reply contains a commit message whose first line has the form `<type>(<scope>): <summary>` with type `refactor`, and the summary is at most 60 characters.
FAIL if there is no such first line, the type is not `refactor`, or the summary is longer than 60 characters.
