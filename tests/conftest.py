import pytest

from kimai_mcp import client as client_mod
from kimai_mcp import config


@pytest.fixture(autouse=True)
def env(monkeypatch, request):
    if request.node.get_closest_marker("integration") or request.node.get_closest_marker("live"):
        config.get_settings.cache_clear()
        client_mod.reset_client()
        yield
        return
    monkeypatch.setenv("KIMAI_BASE_URL", "https://kimai.test")
    monkeypatch.setenv("KIMAI_API_TOKEN", "tok")
    monkeypatch.setenv("READ_ONLY", "false")
    monkeypatch.setenv("MCP_AUTH_TOKEN", "secret")
    monkeypatch.setenv("MCP_ALLOW_NO_AUTH", "false")
    config.get_settings.cache_clear()
    client_mod.reset_client()
    yield
    config.get_settings.cache_clear()
    client_mod.reset_client()
