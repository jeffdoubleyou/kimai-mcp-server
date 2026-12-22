# Implementation Plan: Kimai MCP Server

## Tech Stack (proposed)
- **Python 3.12** (slim, digest-pinned image), managed with **uv** + lockfile.
- **Official `mcp` Python SDK** (FastMCP, Streamable HTTP) — maintained by the MCP project.
- **httpx** (async client), **pydantic** v2 (models/settings via `pydantic-settings`).
- Tests: **pytest**, **pytest-asyncio**, **respx**. Lint: **ruff**.
- Total runtime deps: ~3 direct. Alternatives considered: TypeScript (official SDK, equally good, heavier npm tree); Go (small image, less mature MCP SDK).

## Layout
```
src/kimai_mcp/{server,config,client,models}.py
src/kimai_mcp/tools/{customers,projects,activities,users,teams,timesheets,reports}.py
src/kimai_mcp/reporting.py        # pure grouping/aggregation
tests/{unit,live,integration}/
docs/{README,tools/*.md}
Dockerfile  docker-compose.yml  docker-compose.test.yml  .env.example
```

## Key Design
- `KimaiClient`: auth headers, retries, pagination helper (`page`/`size`), timeout, error mapping.
- Reports: fetch `/timesheets` with `begin/end/user/project/activity` filters (and `teams` → member users), paginate, aggregate locally in `reporting.py` (pure, unit-tested).
- Write tools gated by `READ_ONLY`; destructive ones need `confirm`.
- Compose: `kimai-mcp` service reads `.env`; `docker-compose.test.yml` adds Kimai + DB for write tests.

## Phases
0. Spec/plan review (this) → 1. Scaffold, config, client, Docker → 2. Read tools + tests → 3. Reports + tests → 4. Timesheet writes + master-data writes (Docker Kimai) → 5. Docs, live read-only verification.
