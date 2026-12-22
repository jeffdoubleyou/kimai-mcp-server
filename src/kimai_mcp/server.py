"""ASGI app: MCP Streamable HTTP + auth middleware + health endpoint."""

from __future__ import annotations

import hmac
import json
import logging
import sys

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings

from . import tools  # noqa: F401  (registers tools)
from .app import mcp
from .client import request_token
from .config import get_settings

log = logging.getLogger("kimai_mcp")


class GateMiddleware:
    """Health check, MCP bearer-token auth, and per-client Kimai token (X-Kimai-Token)."""

    def __init__(self, app, auth_token: str | None):
        self.app = app
        self.auth_token = auth_token

    async def _reply(self, send, status: int, body: dict, extra: list | None = None):
        data = json.dumps(body).encode()
        headers = [(b"content-type", b"application/json"), *(extra or [])]
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": data})

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        if scope["path"] == "/healthz":
            return await self._reply(send, 200, {"status": "ok"})

        headers = {k.decode().lower(): v.decode() for k, v in scope["headers"]}
        if self.auth_token is not None:
            supplied = headers.get("authorization", "")
            expected = f"Bearer {self.auth_token}"
            if not hmac.compare_digest(supplied.encode(), expected.encode()):
                return await self._reply(send, 401, {"error": "unauthorized"}, [(b"www-authenticate", b"Bearer")])
        token = request_token.set(headers.get("x-kimai-token") or None)
        try:
            await self.app(scope, receive, send)
        finally:
            request_token.reset(token)


def build_app():
    s = get_settings()
    auth = s.mcp_auth_token.get_secret_value() if s.mcp_auth_token else None
    if not auth and not s.mcp_allow_no_auth:
        raise SystemExit("MCP_AUTH_TOKEN is required (or set MCP_ALLOW_NO_AUTH=true for local development)")
    hosts = [h.strip() for h in s.mcp_allowed_hosts.split(",") if h.strip()]
    security = TransportSecuritySettings(
        enable_dns_rebinding_protection=bool(hosts), allowed_hosts=hosts, validate_origin=False
    )
    app = mcp.streamable_http_app(transport_security=security, host=s.mcp_host)
    return GateMiddleware(app, auth)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    s = get_settings()
    log.info("Kimai MCP on %s:%s -> %s (read_only=%s)", s.mcp_host, s.mcp_port, s.api_root, s.read_only)
    uvicorn.run(build_app(), host=s.mcp_host, port=s.mcp_port, log_level="info")


if __name__ == "__main__":
    sys.exit(main())
