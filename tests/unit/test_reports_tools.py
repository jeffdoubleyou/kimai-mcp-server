import respx

from kimai_mcp.tools import reports

BASE = "https://kimai.test/api"


def ts(i, day, secs, user, project=10, activity=20):
    return {
        "id": i,
        "begin": f"{day}T09:00:00+0000",
        "end": f"{day}T10:00:00+0000",
        "duration": secs,
        "user": user,
        "project": project,
        "activity": activity,
        "rate": 0,
        "internalRate": 0,
    }


def mock_master(router, timesheets_by_user):
    router.get(f"{BASE}/users", params={"page": "1"}).respond(
        200, json=[{"id": 1, "username": "ann"}, {"id": 2, "username": "bob"}]
    )
    router.get(f"{BASE}/customers").respond(200, json=[{"id": 5, "name": "C"}])
    router.get(f"{BASE}/projects").respond(200, json=[{"id": 10, "name": "P", "customer": 5}])
    router.get(f"{BASE}/activities").respond(200, json=[{"id": 20, "name": "Dev"}])
    router.get(f"{BASE}/users/me").respond(
        200, json={"id": 1, "preferences": [{"name": "first_weekday", "value": "sunday"}]}
    )
    router.get(f"{BASE}/users/1").respond(
        200, json={"id": 1, "preferences": [{"name": "first_weekday", "value": "sunday"}]}
    )

    def handler(request):
        import httpx

        u = request.url.params["user"]
        return httpx.Response(200, json=timesheets_by_user[u], headers={"X-Total-Pages": "1"})

    return router.get(f"{BASE}/timesheets").mock(side_effect=handler)


async def test_report_user_defaults_to_me_and_uses_user_week_start():
    with respx.mock(assert_all_called=False) as router:
        route = mock_master(router, {"1": [ts(1, "2026-01-04", 3600, 1), ts(2, "2026-01-06", 7200, 1)]})
        r = await reports.report_user(begin="2026-01-01", end="2026-01-31", group_by=["week"])
    q = route.calls.last.request.url.params
    assert q["user"] == "1" and q["begin"] == "2026-01-01T00:00:00" and q["end"] == "2026-01-31T23:59:59"
    assert r["week_starts_on"] == "sunday"
    assert r["groups"][0]["week"] == "2026-01-04" and r["groups"][0]["hours"] == 3.0
    assert r["totals"]["hours"] == 3.0


async def test_report_project_uses_all_users_and_groups_by_user():
    with respx.mock(assert_all_called=False) as router:
        route = mock_master(router, {"all": [ts(1, "2026-01-05", 3600, 1), ts(2, "2026-01-05", 1800, 2)]})
        r = await reports.report_project(project_id=10, begin="2026-01-01", end="2026-01-31")
    assert route.calls.last.request.url.params["project"] == "10"
    assert {(g["user"], g["hours"]) for g in r["groups"]} == {("ann", 1.0), ("bob", 0.5)}


async def test_report_activity_filters_activity():
    with respx.mock(assert_all_called=False) as router:
        route = mock_master(router, {"all": [ts(1, "2026-01-05", 3600, 1)]})
        r = await reports.report_activity(
            activity_id=20, begin="2026-01-01", end="2026-01-31", group_by=["month"], detail=True
        )
    assert route.calls.last.request.url.params["activity"] == "20"
    assert r["groups"][0]["month"] == "2026-01" and len(r["entries"]) == 1


async def test_report_team_fetches_each_member():
    with respx.mock(assert_all_called=False) as router:
        router.get(f"{BASE}/teams/3").respond(
            200, json={"id": 3, "name": "T", "members": [{"user": {"id": 1}, "teamlead": True}, {"user": {"id": 2}}]}
        )
        mock_master(router, {"1": [ts(1, "2026-01-05", 3600, 1)], "2": [ts(2, "2026-01-05", 3600, 2)]})
        r = await reports.report_team(team_id=3, begin="2026-01-01", end="2026-01-31", group_by=["user", "day"])
    assert r["team"] == "T" and r["totals"]["hours"] == 2.0 and len(r["groups"]) == 2


async def test_report_paginates_and_flags_truncation(monkeypatch):
    monkeypatch.setenv("REPORT_MAX_ENTRIES", "2")
    from kimai_mcp import config

    config.get_settings.cache_clear()
    import httpx

    with respx.mock(assert_all_called=False) as router:
        mock_master(router, {})
        router.get(f"{BASE}/timesheets").mock(
            return_value=httpx.Response(
                200, json=[ts(1, "2026-01-05", 60, 1), ts(2, "2026-01-05", 60, 1)], headers={"X-Total-Pages": "3"}
            )
        )
        r = await reports.report_user(begin="2026-01-01", end="2026-01-31", user_id=1)
    assert r["truncated"] is True and r["totals"]["entries"] == 2
