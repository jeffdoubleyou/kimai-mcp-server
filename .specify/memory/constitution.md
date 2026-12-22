# Kimai MCP Server Constitution

1. **Minimal supply chain** — Few, well-maintained, pinned dependencies (lockfile, digest-pinned base image). No third-party Kimai MCP code.
2. **Secrets never committed** — Real config lives in `.env` / compose overrides, both git-ignored. Only `.env.example` is tracked. Secrets are never logged or returned by tools.
3. **Safe by default** — Read-only live testing against production; writes tested only against a local Docker Kimai. A `READ_ONLY` mode disables all mutating tools; destructive tools require explicit `confirm=true`.
4. **Tested** — Every tool has unit tests (HTTP mocked); all must pass before work is complete.
5. **Documented** — Every tool is documented in Markdown with usage examples.
6. **Portable** — Runs on Linux via Docker Compose only; no host dependencies.
