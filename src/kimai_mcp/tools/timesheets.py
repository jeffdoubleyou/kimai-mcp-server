"""Recording and listing time."""

from __future__ import annotations

from typing import Any

from ..app import mcp
from ..client import get_client
from ..guards import require_confirm, require_write
from ..reports import kimai_dt


@mcp.tool()
async def timesheet_list(
    begin: str | None = None,
    end: str | None = None,
    user_id: int | None = None,
    customer_id: int | None = None,
    project_id: int | None = None,
    activity_id: int | None = None,
    term: str | None = None,
    active: bool | None = None,
    page: int = 1,
    size: int = 50,
) -> dict:
    """List time entries (newest first). Other users' entries need Kimai permission; default is the token's user."""
    return await get_client().page(
        "/timesheets",
        page,
        size,
        begin=kimai_dt(begin) if begin else None,
        end=kimai_dt(end, end=True) if end else None,
        user=user_id,
        customer=customer_id,
        project=project_id,
        activity=activity_id,
        term=term,
        active=("1" if active else "0") if active is not None else None,
    )


@mcp.tool()
async def timesheet_get(timesheet_id: int) -> dict:
    """Get one time entry."""
    return await get_client().get(f"/timesheets/{timesheet_id}")


@mcp.tool()
async def timesheet_recent(size: int = 10) -> list:
    """Recent time entries of the current user (useful to repeat earlier work)."""
    return await get_client().get("/timesheets/recent", size=size)


@mcp.tool()
async def timesheet_active() -> list:
    """Currently running timers of the current user."""
    return await get_client().get("/timesheets/active")


@mcp.tool()
async def timesheet_create(
    project_id: int,
    activity_id: int,
    begin: str,
    end: str | None = None,
    description: str | None = None,
    tags: str | None = None,
    billable: bool | None = None,
    user_id: int | None = None,
    extra: dict[str, Any] | None = None,
) -> dict:
    """Record time for a project (which implies its customer) and activity.

    begin/end are ISO datetimes (YYYY-MM-DDTHH:MM:SS); omit `end` to start a running timer.
    `tags` is comma separated. `user_id` records for another user (needs permission).
    """
    require_write()
    body: dict[str, Any] = {
        "project": project_id,
        "activity": activity_id,
        "begin": kimai_dt(begin),
        "description": description,
        "tags": tags,
        "billable": billable,
        "user": user_id,
        **(extra or {}),
    }
    if end:
        body["end"] = kimai_dt(end)
    return await get_client().request("POST", "/timesheets", json={k: v for k, v in body.items() if v is not None})


@mcp.tool()
async def timesheet_start(
    project_id: int, activity_id: int, description: str | None = None, tags: str | None = None
) -> dict:
    """Start a running timer now."""
    require_write()
    body = {"project": project_id, "activity": activity_id, "description": description, "tags": tags}
    return await get_client().request("POST", "/timesheets", json={k: v for k, v in body.items() if v is not None})


@mcp.tool()
async def timesheet_stop(timesheet_id: int) -> dict:
    """Stop a running timer."""
    require_write()
    return await get_client().request("PATCH", f"/timesheets/{timesheet_id}/stop")


@mcp.tool()
async def timesheet_update(timesheet_id: int, fields: dict[str, Any]) -> dict:
    """Update a time entry. `fields` e.g. {"description": "x", "end": "2026-01-05T17:00:00", "project": 3}."""
    require_write()
    return await get_client().request("PATCH", f"/timesheets/{timesheet_id}", json=fields)


@mcp.tool()
async def timesheet_delete(timesheet_id: int, confirm: bool = False) -> str:
    """Delete a time entry. Requires confirm=true."""
    require_write()
    require_confirm(confirm)
    await get_client().request("DELETE", f"/timesheets/{timesheet_id}")
    return f"Timesheet {timesheet_id} deleted"
