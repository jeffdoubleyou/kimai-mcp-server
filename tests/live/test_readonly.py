"""Read-only smoke tests against a real Kimai. Run: uv run pytest -m live (needs .env with a token)."""

import datetime as dt

import pytest

from kimai_mcp.config import get_settings
from kimai_mcp.tools import master, reports

pytestmark = pytest.mark.live


@pytest.fixture(autouse=True)
def _require_token():
    s = get_settings()
    if not s.kimai_api_token:
        pytest.skip("KIMAI_API_TOKEN not set")


async def test_master_data_readable():
    me = await master.user_me()
    assert me["id"]
    for fn in (master.customer_list, master.project_list, master.activity_list, master.team_list):
        assert "items" in await fn(size=5)


async def test_my_month_report():
    today = dt.date.today()
    r = await reports.report_user(today.replace(day=1).isoformat(), today.isoformat(), group_by=["week", "project"])
    assert "totals" in r
