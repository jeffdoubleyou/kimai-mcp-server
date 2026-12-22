"""Pure aggregation of Kimai timesheet entries (no I/O)."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

TIME_DIMS = ("day", "week", "month", "year")
ENTITY_DIMS = ("user", "customer", "project", "activity")
DIMS = TIME_DIMS + ENTITY_DIMS

_WEEKDAYS = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6}


def validate_group_by(group_by: list[str] | None) -> list[str]:
    group_by = [g.lower() for g in (group_by or [])]
    bad = [g for g in group_by if g not in DIMS]
    if bad:
        raise ValueError(f"Unknown group_by {bad}; allowed: {', '.join(DIMS)}")
    return list(dict.fromkeys(group_by))


def week_start(d: date, first_weekday: str = "monday") -> date:
    first = _WEEKDAYS.get((first_weekday or "monday").lower(), 0)
    return d - timedelta(days=(d.weekday() - first) % 7)


def ref_id(value: Any) -> int | None:
    if isinstance(value, dict):
        return value.get("id")
    return value


def normalize(entry: dict, project_customer: dict[int, int]) -> dict:
    project = ref_id(entry.get("project"))
    customer = project_customer.get(project)
    if customer is None and isinstance(entry.get("project"), dict):
        customer = ref_id(entry["project"].get("customer"))
    return {
        "id": entry.get("id"),
        "begin": entry.get("begin"),
        "end": entry.get("end"),
        "duration": entry.get("duration") or 0,
        "user": ref_id(entry.get("user")),
        "customer": customer,
        "project": project,
        "activity": ref_id(entry.get("activity")),
        "description": entry.get("description"),
        "billable": entry.get("billable"),
        "rate": entry.get("rate") or 0,
        "internal_rate": entry.get("internalRate") or 0,
        "tags": entry.get("tags") or [],
        "running": entry.get("end") is None,
    }


def _key(row: dict, dim: str, first_weekday: str) -> Any:
    if dim in ENTITY_DIMS:
        return row[dim]
    day = date.fromisoformat((row["begin"] or "")[:10])
    if dim == "day":
        return day.isoformat()
    if dim == "week":
        return week_start(day, first_weekday).isoformat()
    if dim == "month":
        return day.strftime("%Y-%m")
    return str(day.year)


def _hours(seconds: int) -> float:
    return round(seconds / 3600, 2)


def aggregate(
    entries: list[dict],
    group_by: list[str],
    names: dict[str, dict[int, str]],
    first_weekday: str = "monday",
    detail: bool = False,
) -> dict:
    rows = [r for r in entries]
    groups: dict[tuple, dict] = {}
    for row in rows:
        key = tuple(_key(row, d, first_weekday) for d in group_by)
        g = groups.setdefault(key, {"duration_seconds": 0, "entries": 0, "rate": 0.0, "internal_rate": 0.0})
        g["duration_seconds"] += row["duration"]
        g["entries"] += 1
        g["rate"] += row["rate"]
        g["internal_rate"] += row["internal_rate"]

    out = []
    for key in sorted(groups, key=lambda k: tuple("" if v is None else str(v) for v in k)):
        item: dict[str, Any] = {}
        for dim, value in zip(group_by, key):
            if dim in ENTITY_DIMS:
                item[f"{dim}_id"] = value
                item[dim] = names.get(dim, {}).get(value)
            else:
                item[dim] = value
        g = groups[key]
        item.update(
            duration_seconds=g["duration_seconds"],
            hours=_hours(g["duration_seconds"]),
            entries=g["entries"],
            rate=round(g["rate"], 2),
            internal_rate=round(g["internal_rate"], 2),
        )
        out.append(item)

    total_seconds = sum(r["duration"] for r in rows)
    result: dict[str, Any] = {
        "group_by": group_by,
        "groups": out,
        "totals": {
            "duration_seconds": total_seconds,
            "hours": _hours(total_seconds),
            "entries": len(rows),
            "rate": round(sum(r["rate"] for r in rows), 2),
            "internal_rate": round(sum(r["internal_rate"] for r in rows), 2),
            "running_entries": sum(1 for r in rows if r["running"]),
        },
    }
    if detail:
        result["entries"] = [
            {
                **r,
                **{f"{d}_name": names.get(d, {}).get(r[d]) for d in ENTITY_DIMS},
                "hours": _hours(r["duration"]),
            }
            for r in sorted(rows, key=lambda r: r["begin"] or "")
        ]
    return result
