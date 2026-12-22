from datetime import date

import pytest

from kimai_mcp import reporting

NAMES = {"user": {1: "ann", 2: "bob"}, "project": {10: "P"}, "activity": {20: "Dev", 21: "QA"}, "customer": {5: "C"}}


def entry(i, begin, hours, user=1, activity=20):
    return {
        "id": i,
        "begin": f"{begin}T09:00:00+0000",
        "end": f"{begin}T10:00:00+0000",
        "duration": int(hours * 3600),
        "user": user,
        "project": 10,
        "activity": activity,
        "rate": hours * 100,
        "internalRate": hours * 50,
    }


ENTRIES = [
    entry(1, "2026-01-04", 2),  # Sunday
    entry(2, "2026-01-05", 1.5),  # Monday
    entry(3, "2026-01-06", 1, user=2, activity=21),
    entry(4, "2026-02-01", 3),
]


def agg(group_by, weekday="monday", detail=False):
    rows = [reporting.normalize(e, {10: 5}) for e in ENTRIES]
    return reporting.aggregate(rows, reporting.validate_group_by(group_by), NAMES, weekday, detail)


def test_week_start_respects_user_preference():
    assert reporting.week_start(date(2026, 1, 4), "monday") == date(2025, 12, 29)
    assert reporting.week_start(date(2026, 1, 4), "sunday") == date(2026, 1, 4)
    assert reporting.week_start(date(2026, 1, 5), "sunday") == date(2026, 1, 4)


def test_group_by_month():
    r = agg(["month"])
    assert [(g["month"], g["hours"]) for g in r["groups"]] == [("2026-01", 4.5), ("2026-02", 3.0)]
    assert r["totals"]["hours"] == 7.5 and r["totals"]["entries"] == 4


def test_group_by_week_monday_vs_sunday():
    mon = {g["week"]: g["hours"] for g in agg(["week"])["groups"]}
    assert mon["2025-12-29"] == 2 and mon["2026-01-05"] == 2.5
    sun = {g["week"]: g["hours"] for g in agg(["week"], "sunday")["groups"]}
    assert sun["2026-01-04"] == 4.5


def test_group_by_user_and_activity_names():
    r = agg(["user", "activity"])
    got = {(g["user"], g["activity"]): g["hours"] for g in r["groups"]}
    assert got == {("ann", "Dev"): 6.5, ("bob", "QA"): 1.0}


def test_customer_derived_from_project():
    r = agg(["customer"])
    assert r["groups"][0]["customer"] == "C" and r["groups"][0]["rate"] == 750.0


def test_no_group_is_single_total_and_detail():
    r = agg([], detail=True)
    assert r["groups"][0]["entries"] == 4 and len(r["entries"]) == 4
    assert r["entries"][0]["user_name"] == "ann"


def test_running_entry_counted():
    row = reporting.normalize(
        {
            "id": 9,
            "begin": "2026-01-05T09:00:00+0000",
            "end": None,
            "duration": None,
            "user": 1,
            "project": 10,
            "activity": 20,
        },
        {},
    )
    r = reporting.aggregate([row], [], NAMES)
    assert r["totals"]["running_entries"] == 1 and r["totals"]["hours"] == 0


def test_invalid_group_by():
    with pytest.raises(ValueError):
        reporting.validate_group_by(["colour"])
