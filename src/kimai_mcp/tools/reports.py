"""Time reports. All aggregation happens locally from Kimai timesheets."""

from __future__ import annotations

from ..app import mcp
from ..client import get_client
from ..reports import build_report


@mcp.tool()
async def report_user(
    begin: str,
    end: str,
    user_id: int | None = None,
    group_by: list[str] | None = None,
    detail: bool = False,
    customer_id: int | None = None,
    project_id: int | None = None,
    activity_id: int | None = None,
) -> dict:
    """Report a user's time between begin and end (YYYY-MM-DD, inclusive). Defaults to the token's user.

    group_by: any of day, week, month, year, customer, project, activity (multi-level). detail=true adds every entry.
    """
    client = get_client()
    if user_id is None:
        user_id = (await client.get("/users/me"))["id"]
    return await build_report(
        client,
        begin=begin,
        end=end,
        group_by=group_by,
        detail=detail,
        user_ids=[user_id],
        project_id=project_id,
        customer_id=customer_id,
        activity_id=activity_id,
        title={"report": "user", "user_id": user_id},
        week_user_id=user_id,
    )


@mcp.tool()
async def report_project(
    project_id: int, begin: str, end: str, group_by: list[str] | None = None, detail: bool = False
) -> dict:
    """Report all users' time on a project (begin/end YYYY-MM-DD, inclusive). Default group_by: ["user"].

    group_by: any of day, week, month, year, user, customer, project, activity (multi-level). detail=true adds every entry.
    """
    return await build_report(
        get_client(),
        begin=begin,
        end=end,
        group_by=group_by if group_by is not None else ["user"],
        detail=detail,
        user_ids=["all"],
        project_id=project_id,
        title={"report": "project", "project_id": project_id},
    )


@mcp.tool()
async def report_activity(
    activity_id: int, begin: str, end: str, group_by: list[str] | None = None, detail: bool = False
) -> dict:
    """Report all users' time on an activity (begin/end YYYY-MM-DD, inclusive). Default group_by: ["user"].

    group_by: any of day, week, month, year, user, customer, project, activity (multi-level). detail=true adds every entry.
    """
    return await build_report(
        get_client(),
        begin=begin,
        end=end,
        group_by=group_by if group_by is not None else ["user"],
        detail=detail,
        user_ids=["all"],
        activity_id=activity_id,
        title={"report": "activity", "activity_id": activity_id},
    )


@mcp.tool()
async def report_team(
    team_id: int, begin: str, end: str, group_by: list[str] | None = None, detail: bool = False
) -> dict:
    """Report the time of all members of a team (begin/end YYYY-MM-DD, inclusive). Default group_by: ["user"].

    group_by: any of day, week, month, year, user, customer, project, activity (multi-level). detail=true adds every entry.
    """
    client = get_client()
    team = await client.get(f"/teams/{team_id}")
    members = [m["user"]["id"] if isinstance(m.get("user"), dict) else m["user"] for m in team.get("members", [])]
    if not members:
        raise ValueError(f"Team {team_id} has no members")
    return await build_report(
        client,
        begin=begin,
        end=end,
        group_by=group_by if group_by is not None else ["user"],
        detail=detail,
        user_ids=members,
        title={"report": "team", "team_id": team_id, "team": team.get("name"), "members": members},
        week_user_id=None,
    )
