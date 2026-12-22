"""Customers, projects, activities, users and teams."""

from __future__ import annotations

from typing import Any

from ..app import mcp
from ..client import get_client
from ..guards import require_confirm, require_write


def _vis(include_hidden: bool) -> int:
    return 3 if include_hidden else 1


# ---- customers -------------------------------------------------------------
@mcp.tool()
async def customer_list(term: str | None = None, include_hidden: bool = False, page: int = 1, size: int = 50) -> dict:
    """List/search customers. `term` searches name and other text fields."""
    return await get_client().page("/customers", page, size, term=term, visible=_vis(include_hidden))


@mcp.tool()
async def customer_get(customer_id: int) -> dict:
    """Get one customer by ID."""
    return await get_client().get(f"/customers/{customer_id}")


@mcp.tool()
async def customer_create(
    name: str, country: str = "US", currency: str = "USD", timezone: str = "UTC", extra: dict[str, Any] | None = None
) -> dict:
    """Create a customer. `extra` holds any other Kimai customer fields (e.g. comment, number, visible)."""
    require_write()
    body = {"name": name, "country": country, "currency": currency, "timezone": timezone, **(extra or {})}
    return await get_client().request("POST", "/customers", json=body)


@mcp.tool()
async def customer_update(customer_id: int, fields: dict[str, Any]) -> dict:
    """Update a customer. `fields` is a partial Kimai customer object, e.g. {"name": "New", "visible": false}."""
    require_write()
    return await get_client().request("PATCH", f"/customers/{customer_id}", json=fields)


@mcp.tool()
async def customer_delete(customer_id: int, confirm: bool = False) -> str:
    """Delete a customer and (in Kimai) all its projects, activities and timesheets. Requires confirm=true."""
    require_write()
    require_confirm(confirm)
    await get_client().request("DELETE", f"/customers/{customer_id}")
    return f"Customer {customer_id} deleted"


# ---- projects --------------------------------------------------------------
@mcp.tool()
async def project_list(
    term: str | None = None,
    customer_id: int | None = None,
    include_hidden: bool = False,
    page: int = 1,
    size: int = 50,
) -> dict:
    """List/search projects, optionally for one customer."""
    return await get_client().page(
        "/projects", page, size, term=term, customer=customer_id, visible=_vis(include_hidden)
    )


@mcp.tool()
async def project_get(project_id: int) -> dict:
    """Get one project by ID."""
    return await get_client().get(f"/projects/{project_id}")


@mcp.tool()
async def project_create(name: str, customer_id: int, extra: dict[str, Any] | None = None) -> dict:
    """Create a project for a customer. `extra`: other Kimai fields (start, end, budget, globalActivities, ...)."""
    require_write()
    return await get_client().request(
        "POST", "/projects", json={"name": name, "customer": customer_id, **(extra or {})}
    )


@mcp.tool()
async def project_update(project_id: int, fields: dict[str, Any]) -> dict:
    """Update a project. `fields` is a partial Kimai project object."""
    require_write()
    return await get_client().request("PATCH", f"/projects/{project_id}", json=fields)


@mcp.tool()
async def project_delete(project_id: int, confirm: bool = False) -> str:
    """Delete a project and its timesheets. Requires confirm=true."""
    require_write()
    require_confirm(confirm)
    await get_client().request("DELETE", f"/projects/{project_id}")
    return f"Project {project_id} deleted"


# ---- activities ------------------------------------------------------------
@mcp.tool()
async def activity_list(
    term: str | None = None,
    project_id: int | None = None,
    globals_only: bool = False,
    include_hidden: bool = False,
    page: int = 1,
    size: int = 50,
) -> dict:
    """List/search activities, optionally for one project (includes global ones) or only global activities."""
    return await get_client().page(
        "/activities",
        page,
        size,
        term=term,
        project=project_id,
        globals="true" if globals_only else None,
        visible=_vis(include_hidden),
    )


@mcp.tool()
async def activity_get(activity_id: int) -> dict:
    """Get one activity by ID."""
    return await get_client().get(f"/activities/{activity_id}")


@mcp.tool()
async def activity_create(name: str, project_id: int | None = None, extra: dict[str, Any] | None = None) -> dict:
    """Create an activity; omit project_id for a global activity."""
    require_write()
    body = {"name": name, **({"project": project_id} if project_id else {}), **(extra or {})}
    return await get_client().request("POST", "/activities", json=body)


@mcp.tool()
async def activity_update(activity_id: int, fields: dict[str, Any]) -> dict:
    """Update an activity. `fields` is a partial Kimai activity object."""
    require_write()
    return await get_client().request("PATCH", f"/activities/{activity_id}", json=fields)


@mcp.tool()
async def activity_delete(activity_id: int, confirm: bool = False) -> str:
    """Delete an activity and its timesheets. Requires confirm=true."""
    require_write()
    require_confirm(confirm)
    await get_client().request("DELETE", f"/activities/{activity_id}")
    return f"Activity {activity_id} deleted"


# ---- users (disable only, never delete) ------------------------------------
@mcp.tool()
async def user_list(term: str | None = None, include_disabled: bool = False, page: int = 1, size: int = 50) -> dict:
    """List/search users."""
    return await get_client().page("/users", page, size, term=term, visible=3 if include_disabled else 1)


@mcp.tool()
async def user_get(user_id: int) -> dict:
    """Get one user by ID."""
    return await get_client().get(f"/users/{user_id}")


@mcp.tool()
async def user_me() -> dict:
    """Get the user that owns the API token (includes preferences such as first weekday)."""
    return await get_client().get("/users/me")


@mcp.tool()
async def user_create(
    username: str,
    email: str,
    password: str,
    language: str = "en",
    timezone: str = "UTC",
    roles: list[str] | None = None,
    extra: dict[str, Any] | None = None,
) -> dict:
    """Create a user (needs admin permissions). `roles` may hold ROLE_TEAMLEAD/ROLE_ADMIN/ROLE_SUPER_ADMIN; ROLE_USER is implicit."""
    require_write()
    body = {
        "username": username,
        "email": email,
        "plainPassword": password,
        "language": language,
        "timezone": timezone,
        "roles": roles or [],
        **(extra or {}),
    }
    return await get_client().request("POST", "/users", json=body)


@mcp.tool()
async def user_update(user_id: int, fields: dict[str, Any]) -> dict:
    """Update a user. Use {"enabled": false} to disable. Users cannot be deleted through this server."""
    require_write()
    return await get_client().request("PATCH", f"/users/{user_id}", json=fields)


@mcp.tool()
async def user_set_enabled(user_id: int, enabled: bool) -> dict:
    """Enable or disable a user (disabling is the only way to remove a user's access)."""
    require_write()
    return await get_client().request("PATCH", f"/users/{user_id}", json={"enabled": enabled})


# ---- teams -----------------------------------------------------------------
@mcp.tool()
async def team_list(term: str | None = None, page: int = 1, size: int = 50) -> dict:
    """List teams."""
    res = await get_client().page("/teams", page, size)
    if term:
        res["items"] = [t for t in res["items"] if term.lower() in (t.get("name") or "").lower()]
    return res


@mcp.tool()
async def team_get(team_id: int) -> dict:
    """Get a team with its members, team leads and assigned customers/projects/activities."""
    return await get_client().get(f"/teams/{team_id}")


@mcp.tool()
async def team_create(
    name: str, members: list[dict[str, Any]] | None = None, extra: dict[str, Any] | None = None
) -> dict:
    """Create a team. `members` is a list like [{"user": 5, "teamlead": true}]; a team needs at least one team lead."""
    require_write()
    body = {"name": name, "members": members or [], **(extra or {})}
    return await get_client().request("POST", "/teams", json=body)


@mcp.tool()
async def team_update(team_id: int, fields: dict[str, Any]) -> dict:
    """Update a team. `fields` is a partial Kimai team object (name, color, members, ...)."""
    require_write()
    return await get_client().request("PATCH", f"/teams/{team_id}", json=fields)


@mcp.tool()
async def team_delete(team_id: int, confirm: bool = False) -> str:
    """Delete a team. Requires confirm=true."""
    require_write()
    require_confirm(confirm)
    await get_client().request("DELETE", f"/teams/{team_id}")
    return f"Team {team_id} deleted"


@mcp.tool()
async def team_add_member(team_id: int, user_id: int) -> dict:
    """Add a user to a team."""
    require_write()
    return await get_client().request("POST", f"/teams/{team_id}/members/{user_id}")


@mcp.tool()
async def team_remove_member(team_id: int, user_id: int) -> dict:
    """Remove a user from a team."""
    require_write()
    return await get_client().request("DELETE", f"/teams/{team_id}/members/{user_id}")
