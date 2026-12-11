# Review instructions

<!-- Code Review and recent /code-review read this file from the DEFAULT branch, never from the PR. -->

## What "Important" means here
Wrong results, leaked data, a broken migration, or anything that blocks a rollback.
Style and naming are Nit at most.

## Always check
- Database queries are scoped to the caller's tenant.
- New API routes have an integration test.
- Money is handled as integer cents, never floats.

## Keep it quiet
- Report at most five Nits.
- Skip generated files, lockfiles and `migrations/versions/`.
- Every behavior claim needs a file and line. Don't guess filenames.
- Start with a one-line summary: number of findings by severity, or "No issues found".
