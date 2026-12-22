# Feature Specification: Kimai MCP Server

**Status**: Draft — awaiting review
**Source**: BUILD.md

## User Scenarios

### US1 (P1) – Read & search master data
As a user of an MCP client, I list/search/view Customers, Projects, Activities, Users, Teams.
- Given a valid API key, when I search projects by customer/term, then I get paged results with IDs and names.

### US2 (P1) – Report on a user's time
Summarize a user's timesheets over a date range grouped by day, week, month, customer, project, activity; or full detail.

### US3 (P1) – Report on project / activity / team time
- Project: grouped by user, activity, day/week/month.
- Activity: grouped by user, interval.
- Team: grouped by user, project, activity, interval.

### US4 (P2) – Record time
Start/stop a timer or create/edit/delete a timesheet entry for a customer/project/activity (customer is implied by project; validated).

### US5 (P2) – Manage master data
Create, edit, delete Customers, Projects, Activities, Users, Teams (incl. team membership). Mutations only when `READ_ONLY=false`; deletes require `confirm=true`.

### US6 (P3) – Operability
Docker Compose deployment, health endpoint, documentation, tests.

## Functional Requirements
- FR-1 Expose an MCP server over **Streamable HTTP** (`/mcp`), plus `/healthz`.
- FR-2 Talk to Kimai REST API (`KIMAI_BASE_URL`) with an API token (see Q1).
- FR-3 Tools (draft names): `{customer,project,activity,user,team}_{list,get,create,update,delete}`, `team_{add,remove}_member`, `timesheet_{list,create,update,delete,start,stop,recent}`, `report_user`, `report_project`, `report_activity`, `report_team`, `server_info`.
- FR-4 Reports take `begin`, `end` (ISO dates, optional timezone), `group_by` (list from: day, week, month, year, user, customer, project, activity), `detail` (bool). Output: JSON with per-group duration (seconds + hours) and rate/total where permitted; reports paginate Kimai results fully (with a configurable safety cap).
- FR-5 Config via `.env`; compose overrides allowed; `.env` and override files git-ignored.
- FR-6 `READ_ONLY` (default **true**) blocks all write tools.
- FR-7 Secrets never logged/returned. Errors from Kimai are mapped to clear tool errors.
- FR-8 Markdown docs with examples for every tool; unit tests for every tool.
- FR-9 Authorization is enforced by Kimai: the key's user permissions bound what tools can see (team/other-user reports need the right role).

## Non-functional
- Kimai version unknown: detect at startup via `/api/version` and degrade on unsupported endpoints.
- Server itself needs auth: see Q3.

## Testing
- Unit: pytest + respx/httpx mock, every tool, plus group-by logic.
- Live read-only: opt-in marker (`pytest -m live`) against tracking.sangoma.com using a read-only key from `.env`.
- Write tests: against a Docker Kimai (compose `test` profile with MariaDB/SQLite, seeded admin + API token via init script).

## Decisions (from review)
1. Auth: Kimai 2 **Bearer API token** only.
2. Kimai key: server-wide `KIMAI_API_TOKEN` from `.env` by default; a client may override per request with an `X-Kimai-Token` header on its MCP connection.
3. `/mcp` protected by `MCP_AUTH_TOKEN` (Bearer, `Authorization` header); required unless `MCP_ALLOW_NO_AUTH=true`.
4. https base URL is fine (`KIMAI_BASE_URL=https://tracking.sangoma.com`).
5. Week start follows the Kimai user's preference (`first_weekday` in `/api/users/me`), fallback Monday.
6. Users are **disabled only** — no user delete tool.
