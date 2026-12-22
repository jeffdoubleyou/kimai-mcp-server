"""Full write-path flow against the disposable docker Kimai (see docker-compose.test.yml)."""

import pytest

from kimai_mcp.tools import master, reports, timesheets

pytestmark = pytest.mark.integration


async def test_full_flow():
    me = await master.user_me()

    cust = await master.customer_create("MCP Test Customer")
    proj = await master.project_create("MCP Test Project", cust["id"])
    act = await master.activity_create("MCP Test Activity", proj["id"])
    assert (await master.customer_list(term="MCP Test"))["items"]
    assert (await master.activity_list(project_id=proj["id"]))["items"]

    await master.customer_update(cust["id"], {"comment": "hello"})
    assert (await master.customer_get(cust["id"]))["comment"] == "hello"

    user = await master.user_create("mcp_tester", "mcp_tester@test.local", "Sup3r-secret-pw")
    await master.user_set_enabled(user["id"], False)
    assert (await master.user_get(user["id"]))["enabled"] is False

    team = await master.team_create("MCP Team", [{"user": me["id"], "teamlead": True}])
    await master.team_add_member(team["id"], user["id"])
    members = [m["user"]["id"] for m in (await master.team_get(team["id"]))["members"]]
    assert user["id"] in members
    await master.team_remove_member(team["id"], user["id"])

    t1 = await timesheets.timesheet_create(proj["id"], act["id"], "2026-01-05T09:00:00", "2026-01-05T11:00:00", "work")
    t2 = await timesheets.timesheet_create(proj["id"], act["id"], "2026-01-06T09:00:00", "2026-01-06T10:30:00")
    await timesheets.timesheet_update(t2["id"], {"description": "edited"})
    assert (await timesheets.timesheet_get(t2["id"]))["description"] == "edited"

    running = await timesheets.timesheet_start(proj["id"], act["id"], "timer")
    assert any(a["id"] == running["id"] for a in await timesheets.timesheet_active())
    await timesheets.timesheet_stop(running["id"])
    await timesheets.timesheet_delete(running["id"], confirm=True)

    rep = await reports.report_user("2026-01-01", "2026-01-31", project_id=proj["id"], group_by=["month", "activity"])
    assert rep["totals"]["hours"] == 3.5 and rep["groups"][0]["activity"] == "MCP Test Activity"
    rep = await reports.report_project(proj["id"], "2026-01-01", "2026-01-31", group_by=["user", "day"], detail=True)
    assert rep["totals"]["entries"] == 2 and len(rep["entries"]) == 2
    rep = await reports.report_activity(act["id"], "2026-01-01", "2026-01-31", group_by=["week"])
    assert rep["totals"]["hours"] == 3.5
    rep = await reports.report_team(team["id"], "2026-01-01", "2026-01-31", group_by=["user", "project", "activity"])
    assert rep["totals"]["hours"] == 3.5

    await timesheets.timesheet_delete(t1["id"], confirm=True)
    await timesheets.timesheet_delete(t2["id"], confirm=True)
    await master.team_delete(team["id"], confirm=True)
    await master.activity_delete(act["id"], confirm=True)
    await master.project_delete(proj["id"], confirm=True)
    await master.customer_delete(cust["id"], confirm=True)
