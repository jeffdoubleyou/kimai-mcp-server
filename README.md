# Kimai MCP Server

An [MCP](https://modelcontextprotocol.io) server (Streamable HTTP) for managing and reporting on a
[Kimai 2](https://www.kimai.org) time-tracking system. Python 3.12, official `mcp` SDK, `httpx`; deployed with Docker Compose.

## Quick start

```bash
cp .env.example .env          # then edit (git-ignored)
openssl rand -hex 32          # -> MCP_AUTH_TOKEN
docker compose up -d --build
curl http://127.0.0.1:8000/healthz
```

MCP endpoint: `http://127.0.0.1:8000/mcp` with header `Authorization: Bearer <MCP_AUTH_TOKEN>`.

Example client config (VS Code / Copilot style):

```json
{ "servers": { "kimai": {
    "type": "http", "url": "http://127.0.0.1:8000/mcp",
    "headers": { "Authorization": "Bearer <MCP_AUTH_TOKEN>" } } } }
```

## Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `KIMAI_BASE_URL` | – | Kimai URL, e.g. `https://tracking.example.com` (`/api` optional) |
| `KIMAI_API_TOKEN` | – | Kimai 2 Bearer API token (profile → API access) |
| `READ_ONLY` | `true` | `false` enables write tools |
| `MCP_AUTH_TOKEN` | – | Required bearer token for `/mcp` |
| `MCP_ALLOW_NO_AUTH` | `false` | Dev only: start without `MCP_AUTH_TOKEN` |
| `MCP_PUBLISH` | `127.0.0.1:8000` | Host `ip:port` published by compose |
| `MCP_ALLOWED_HOSTS` | – | Optional comma-separated Host allow-list |
| `KIMAI_VERIFY_TLS` | `true` | Verify Kimai TLS certificate |
| `REPORT_MAX_ENTRIES` | `20000` | Cap on entries per report (`truncated: true` if hit) |

Override with standard compose mechanisms (`docker-compose.override.yml`, `environment:`); override files and
`.env` are git-ignored — never commit them.

**Per-client Kimai key:** a client may send `X-Kimai-Token: <its own Kimai token>` on its MCP connection; it is used
instead of `KIMAI_API_TOKEN` for that request. Kimai itself enforces what each key may see/do.

## Safety model

- `READ_ONLY=true` (default) rejects every create/update/delete/record-time tool.
- Delete tools need `confirm=true`. There is **no user delete** tool — disable users with `user_set_enabled`.
- Secrets are never logged or returned.

## Tools

See [docs/tools](docs/tools/README.md) for every tool with examples:
[customers](docs/tools/customers.md) · [projects](docs/tools/projects.md) · [activities](docs/tools/activities.md) ·
[users](docs/tools/users.md) · [teams](docs/tools/teams.md) · [timesheets](docs/tools/timesheets.md) ·
[reports](docs/tools/reports.md)

## Development & testing

```bash
uv sync
uv run pytest                                   # unit tests (HTTP mocked, incl. end-to-end MCP over HTTP)
uv run pytest -m live                           # read-only smoke tests against the Kimai in .env
# Write-path tests against a disposable Kimai (docker):
docker compose -f docker-compose.test.yml up -d --wait
tests/integration/bootstrap.sh                  # creates a test API token in .env.test (git-ignored)
docker compose -f docker-compose.test.yml run --rm --build runner
docker compose -f docker-compose.test.yml down -v
```

Specifications (spec-kit): [specs/001-kimai-mcp-server](specs/001-kimai-mcp-server/spec.md).
