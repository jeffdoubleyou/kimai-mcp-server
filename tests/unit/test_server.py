import httpx
import pytest

from kimai_mcp import config
from kimai_mcp.server import build_app


def client(app):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


async def test_health_needs_no_auth():
    async with client(build_app()) as c:
        assert (await c.get("/healthz")).json() == {"status": "ok"}


@pytest.mark.parametrize("header", [{}, {"Authorization": "Bearer wrong"}])
async def test_mcp_requires_bearer(header):
    async with client(build_app()) as c:
        r = await c.post("/mcp", json={}, headers=header)
    assert r.status_code == 401


async def test_end_to_end_mcp_over_http(monkeypatch):
    """Real uvicorn server + real MCP client: auth, tool listing, and per-client Kimai token."""
    import asyncio

    import httpx2
    import respx
    import uvicorn
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    server = uvicorn.Server(uvicorn.Config(build_app(), host="127.0.0.1", port=18765, log_level="error"))
    task = asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.05)
    try:
        bad = httpx.AsyncClient(headers={"Authorization": "Bearer nope"})
        assert (await bad.post("http://127.0.0.1:18765/mcp", json={})).status_code == 401

        http = httpx2.AsyncClient(headers={"Authorization": "Bearer secret", "X-Kimai-Token": "client-key"})
        with respx.mock(assert_all_called=False) as router:
            me = router.get("https://kimai.test/api/users/me").respond(200, json={"id": 1, "username": "ann"})
            async with streamable_http_client("http://127.0.0.1:18765/mcp", http_client=http) as streams:
                async with ClientSession(streams[0], streams[1]) as c:
                    await c.initialize()
                    tools = await c.list_tools()
                    assert "report_user" in {t.name for t in tools.tools}
                    res = await c.call_tool("user_me", {})
                    assert not res.is_error
            assert me.calls.last.request.headers["authorization"] == "Bearer client-key"
    finally:
        server.should_exit = True
        await task


async def test_refuses_to_start_without_auth(monkeypatch):
    monkeypatch.delenv("MCP_AUTH_TOKEN")
    config.get_settings.cache_clear()
    with pytest.raises(SystemExit):
        build_app()
    monkeypatch.setenv("MCP_ALLOW_NO_AUTH", "true")
    config.get_settings.cache_clear()
    build_app()
