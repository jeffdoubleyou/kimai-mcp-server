"""Fetch timesheets + master data and build reports."""

from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any

import httpx

from . import reporting
from .client import KimaiClient, KimaiError


def kimai_dt(value: str, end: bool = False) -> str:
    """Accept YYYY-MM-DD or a full ISO datetime; return Kimai's local datetime format."""
    value = value.strip()
    if len(value) == 10:
        return f"{value}T{'23:59:59' if end else '00:00:00'}"
    return datetime.fromisoformat(value).strftime("%Y-%m-%dT%H:%M:%S")


async def first_weekday(client: KimaiClient, user_id: int | None = None) -> str:
    try:
        user = await client.get(f"/users/{user_id}" if user_id else "/users/me")
    except (KimaiError, httpx.HTTPError):
        return "monday"
    for pref in user.get("preferences", []) if isinstance(user, dict) else []:
        if pref.get("name") in ("first_weekday", "firstDayOfWeek"):
            return str(pref.get("value") or "monday")
    return "monday"


async def _lookup(client: KimaiClient, path: str, **params: Any) -> list[dict]:
    items, _ = await client.all(path, limit=50000, **params)
    return items


async def load_names(client: KimaiClient) -> tuple[dict[str, dict[int, str]], dict[int, int]]:
    users, customers, projects, activities = await asyncio.gather(
        _lookup(client, "/users", visible=3),
        _lookup(client, "/customers", visible=3),
        _lookup(client, "/projects", visible=3),
        _lookup(client, "/activities", visible=3),
    )
    names = {
        "user": {u["id"]: u.get("alias") or u.get("username") for u in users},
        "customer": {c["id"]: c["name"] for c in customers},
        "project": {p["id"]: p["name"] for p in projects},
        "activity": {a["id"]: a["name"] for a in activities},
    }
    project_customer = {p["id"]: reporting.ref_id(p.get("customer")) for p in projects}
    return names, project_customer


async def build_report(
    client: KimaiClient,
    *,
    begin: str,
    end: str,
    group_by: list[str] | None,
    detail: bool,
    user_ids: list[int | str],
    project_id: int | None = None,
    customer_id: int | None = None,
    activity_id: int | None = None,
    title: dict | None = None,
    week_user_id: int | None = None,
) -> dict:
    group_by = reporting.validate_group_by(group_by)
    params = {
        "begin": kimai_dt(begin),
        "end": kimai_dt(end, end=True),
        "project": project_id,
        "customer": customer_id,
        "activity": activity_id,
        "order": "ASC",
        "orderBy": "begin",
    }
    names, project_customer = await load_names(client)

    sem = asyncio.Semaphore(4)

    async def fetch(uid: int | str) -> tuple[list, bool]:
        async with sem:
            return await client.all("/timesheets", user=uid, **params)

    results = await asyncio.gather(*(fetch(u) for u in user_ids))
    raw = [e for items, _ in results for e in items]
    truncated = any(t for _, t in results)
    entries = [reporting.normalize(e, project_customer) for e in raw]
    if customer_id is not None:
        entries = [e for e in entries if e["customer"] == customer_id]

    weekday = await first_weekday(client, week_user_id) if "week" in group_by else "monday"
    report = reporting.aggregate(entries, group_by, names, weekday, detail)
    return {
        **(title or {}),
        "begin": params["begin"],
        "end": params["end"],
        "week_starts_on": weekday if "week" in group_by else None,
        "truncated": truncated,
        **report,
    }
