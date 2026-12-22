"""Every tool: correct HTTP call, auth header, and write/confirm guards."""

import json

import pytest
import respx

from kimai_mcp import config
from kimai_mcp.app import mcp
from kimai_mcp.tools import master, timesheets

BASE = "https://kimai.test/api"

# (tool, kwargs, method, path, expected query subset, expected json body or None)
CASES = [
    ("customer_list", dict(term="acme"), "GET", "/customers", {"term": "acme", "visible": "1", "page": "1"}, None),
    ("customer_get", dict(customer_id=3), "GET", "/customers/3", {}, None),
    (
        "customer_create",
        dict(name="A"),
        "POST",
        "/customers",
        {},
        {"name": "A", "country": "US", "currency": "USD", "timezone": "UTC"},
    ),
    ("customer_update", dict(customer_id=3, fields={"name": "B"}), "PATCH", "/customers/3", {}, {"name": "B"}),
    ("customer_delete", dict(customer_id=3, confirm=True), "DELETE", "/customers/3", {}, None),
    (
        "project_list",
        dict(customer_id=2, include_hidden=True),
        "GET",
        "/projects",
        {"customer": "2", "visible": "3"},
        None,
    ),
    ("project_get", dict(project_id=4), "GET", "/projects/4", {}, None),
    ("project_create", dict(name="P", customer_id=2), "POST", "/projects", {}, {"name": "P", "customer": 2}),
    ("project_update", dict(project_id=4, fields={"visible": False}), "PATCH", "/projects/4", {}, {"visible": False}),
    ("project_delete", dict(project_id=4, confirm=True), "DELETE", "/projects/4", {}, None),
    (
        "activity_list",
        dict(project_id=4, globals_only=True),
        "GET",
        "/activities",
        {"project": "4", "globals": "true"},
        None,
    ),
    ("activity_get", dict(activity_id=5), "GET", "/activities/5", {}, None),
    ("activity_create", dict(name="Dev", project_id=4), "POST", "/activities", {}, {"name": "Dev", "project": 4}),
    ("activity_create", dict(name="Global"), "POST", "/activities", {}, {"name": "Global"}),
    ("activity_update", dict(activity_id=5, fields={"name": "X"}), "PATCH", "/activities/5", {}, {"name": "X"}),
    ("activity_delete", dict(activity_id=5, confirm=True), "DELETE", "/activities/5", {}, None),
    ("user_list", dict(include_disabled=True), "GET", "/users", {"visible": "3"}, None),
    ("user_get", dict(user_id=6), "GET", "/users/6", {}, None),
    ("user_me", {}, "GET", "/users/me", {}, None),
    (
        "user_create",
        dict(username="u", email="u@x.io", password="pw"),
        "POST",
        "/users",
        {},
        {"username": "u", "email": "u@x.io", "plainPassword": "pw", "language": "en", "timezone": "UTC", "roles": []},
    ),
    ("user_update", dict(user_id=6, fields={"alias": "Z"}), "PATCH", "/users/6", {}, {"alias": "Z"}),
    ("user_set_enabled", dict(user_id=6, enabled=False), "PATCH", "/users/6", {}, {"enabled": False}),
    ("team_list", {}, "GET", "/teams", {}, None),
    ("team_get", dict(team_id=7), "GET", "/teams/7", {}, None),
    (
        "team_create",
        dict(name="T", members=[{"user": 1, "teamlead": True}]),
        "POST",
        "/teams",
        {},
        {"name": "T", "members": [{"user": 1, "teamlead": True}]},
    ),
    ("team_update", dict(team_id=7, fields={"color": "#fff"}), "PATCH", "/teams/7", {}, {"color": "#fff"}),
    ("team_delete", dict(team_id=7, confirm=True), "DELETE", "/teams/7", {}, None),
    ("team_add_member", dict(team_id=7, user_id=8), "POST", "/teams/7/members/8", {}, None),
    ("team_remove_member", dict(team_id=7, user_id=8), "DELETE", "/teams/7/members/8", {}, None),
    (
        "timesheet_list",
        dict(begin="2026-01-01", end="2026-01-31", project_id=4, active=True),
        "GET",
        "/timesheets",
        {"begin": "2026-01-01T00:00:00", "end": "2026-01-31T23:59:59", "project": "4", "active": "1"},
        None,
    ),
    ("timesheet_get", dict(timesheet_id=9), "GET", "/timesheets/9", {}, None),
    ("timesheet_recent", {}, "GET", "/timesheets/recent", {}, None),
    ("timesheet_active", {}, "GET", "/timesheets/active", {}, None),
    (
        "timesheet_create",
        dict(project_id=4, activity_id=5, begin="2026-01-02T09:00:00", end="2026-01-02T10:00:00", description="d"),
        "POST",
        "/timesheets",
        {},
        {"project": 4, "activity": 5, "begin": "2026-01-02T09:00:00", "end": "2026-01-02T10:00:00", "description": "d"},
    ),
    ("timesheet_start", dict(project_id=4, activity_id=5), "POST", "/timesheets", {}, {"project": 4, "activity": 5}),
    ("timesheet_stop", dict(timesheet_id=9), "PATCH", "/timesheets/9/stop", {}, None),
    (
        "timesheet_update",
        dict(timesheet_id=9, fields={"description": "e"}),
        "PATCH",
        "/timesheets/9",
        {},
        {"description": "e"},
    ),
    ("timesheet_delete", dict(timesheet_id=9, confirm=True), "DELETE", "/timesheets/9", {}, None),
]

WRITES = [c for c in CASES if c[2] != "GET"]


def find(name):
    return getattr(master, name, None) or getattr(timesheets, name)


@pytest.mark.parametrize("case", CASES, ids=lambda c: f"{c[0]}-{c[2]}")
async def test_tool_http_call(case):
    name, kwargs, method, path, query, body = case
    with respx.mock(assert_all_called=True) as router:
        route = router.route(method=method, path__eq=f"/api{path}").respond(
            200,
            json=[]
            if method == "GET"
            and path.split("/")[-1]
            in ("customers", "projects", "activities", "users", "teams", "timesheets", "recent", "active")
            else {"id": 1},
        )
        await find(name)(**kwargs)
        req = route.calls.last.request
        assert req.headers["authorization"] == "Bearer tok"
        for k, v in query.items():
            assert req.url.params[k] == v
        if body is None:
            assert not req.content
        else:
            assert json.loads(req.content) == body


@pytest.mark.parametrize("case", WRITES, ids=lambda c: f"{c[0]}-{c[2]}")
async def test_write_blocked_in_read_only(case, monkeypatch):
    monkeypatch.setenv("READ_ONLY", "true")
    config.get_settings.cache_clear()
    with respx.mock(assert_all_called=False) as router:
        with pytest.raises(PermissionError):
            await find(case[0])(**case[1])
        assert not router.calls


@pytest.mark.parametrize("name,kwargs", [(c[0], {**c[1], "confirm": False}) for c in CASES if c[0].endswith("_delete")])
async def test_delete_needs_confirm(name, kwargs):
    with respx.mock() as router:
        with pytest.raises(ValueError):
            await find(name)(**kwargs)
        assert not router.calls


async def test_kimai_error_mapped():
    from kimai_mcp.client import KimaiError

    with respx.mock() as router:
        router.get(f"{BASE}/customers/1").respond(403, json={"code": 403, "message": "Access denied."})
        with pytest.raises(KimaiError, match="403.*Access denied"):
            await master.customer_get(1)


async def test_pagination_metadata():
    with respx.mock() as router:
        router.get(f"{BASE}/projects").respond(
            200, json=[{"id": 1}], headers={"X-Page": "2", "X-Total-Pages": "5", "X-Total-Count": "230"}
        )
        res = await master.project_list(page=2)
    assert (res["page"], res["total_pages"], res["total"]) == (2, 5, 230)


async def test_team_list_term_filter():
    with respx.mock() as router:
        router.get(f"{BASE}/teams").respond(200, json=[{"name": "Dev"}, {"name": "Ops"}])
        res = await master.team_list(term="dev")
    assert [t["name"] for t in res["items"]] == ["Dev"]


async def test_per_request_token_overrides_env():
    from kimai_mcp.client import request_token

    with respx.mock() as router:
        route = router.get(f"{BASE}/users/me").respond(200, json={"id": 1})
        t = request_token.set("client-key")
        try:
            await master.user_me()
        finally:
            request_token.reset(t)
        assert route.calls.last.request.headers["authorization"] == "Bearer client-key"


async def test_no_user_delete_tool_and_all_tools_registered():
    names = {t.name for t in await mcp.list_tools()}
    assert "user_delete" not in names
    assert {c[0] for c in CASES} <= names
    assert {"report_user", "report_project", "report_activity", "report_team"} <= names
