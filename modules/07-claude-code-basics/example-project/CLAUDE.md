# Order Service — project notes for Claude

## Commands
- Dependencies: `uv sync`
- All tests: `uv run pytest -q`
- Single test: `uv run pytest tests/test_order.py::test_cancel -q`
- Lint + types: `uv run ruff check . && uv run mypy src`
- Local service: `docker compose up api db` (some of the tests need the db)

## Architecture
- `src/api/` — FastAPI routers. Contains NO business logic; only calls `src/service/`.
- `src/service/` — business rules. Pure Python, accesses the database through `src/repo/`.
- `src/repo/` — SQLAlchemy access layer. Don't write raw SQL; use the query builder.
- `migrations/` — Alembic. If you change a model, generate a migration with `uv run alembic revision --autogenerate`.

## Rules
- Money amounts are always `Decimal`; never `float`. (Cent rounding errors caused invoicing bugs in production in the past.)
- Service functions don't raise; they return `Result[T, Error]` (`src/common/result.py`).
- A new endpoint = router + service + at least one happy-path test and one error-path test.

## Workflow
- After a change, run lint + the relevant tests; don't say "done" until they pass.
- For large changes, propose a plan first and wait for approval.
- Commit messages use the Conventional Commits format (`feat:`, `fix:`, `refactor:`...).

## Known pitfalls
- The `tests/integration/` tests need a running Postgres; for unit tests only, use `-m "not integration"`.
- If you change `src/api/schemas.py`, regenerate the client schema with `uv run python scripts/generate_openapi.py`.
