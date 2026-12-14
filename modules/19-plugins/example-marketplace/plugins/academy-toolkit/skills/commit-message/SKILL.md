---
name: commit-message
description: Writes a commit message in Conventional Commits format from the staged git changes and commits after approval. Use it when the user says "write a commit message", "commit this", "save the changes".
allowed-tools: Bash(git diff:*), Bash(git status), Bash(git log:*)
---

# Writing a commit message

1. Inspect the staged changes with `git status` and `git diff --staged`.
   - If nothing is staged, ask the user which files to add; don't run `git add` yourself.
2. Read the last 10 commits with `git log --oneline -10` and follow the project's existing style.
3. Write the message in this format:
   ```
   <type>(<scope>): <short summary in the imperative mood, at most 60 characters>

   <1-3 sentences explaining WHY it was done. WHAT was done is already visible in the diff.>
   ```
   Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`.
4. If the change contains several unrelated pieces of work, don't write a single message; suggest splitting the commit.
5. Show the message to the user and ask for approval. If approved, commit with `git commit -m`.

## Definition of done
- The message follows the format, the summary doesn't exceed 60 characters, the body explains the "why".
- No commit was made without the user's approval.
