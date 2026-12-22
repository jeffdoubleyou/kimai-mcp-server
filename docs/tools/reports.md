# Reports

All reports take `begin` / `end` (`YYYY-MM-DD`, both inclusive), optional `group_by` and `detail`.

- `group_by`: any combination of `day`, `week`, `month`, `year`, `user`, `customer`, `project`, `activity`
  (multi-level key, e.g. `["user", "week"]`). Empty = one overall total.
- **Weeks start on the Kimai user's own "first weekday" preference** (Monday if unavailable); a week is labelled by
  its first day.
- `detail=true` adds an `entries` list with every timesheet entry (names resolved).
- Result: `groups[]` (`duration_seconds`, `hours`, `entries`, `rate`, `internal_rate` + the grouping keys),
  `totals` (incl. `running_entries`, whose duration counts as 0), `truncated` (true if `REPORT_MAX_ENTRIES` was hit).
- Reports aggregate over what the API key may see; viewing other users' time needs Kimai permission.

| Tool | Arguments | Default `group_by` |
|---|---|---|
| `report_user` | `begin`, `end`, `user_id?` (default: token user), `customer_id?`, `project_id?`, `activity_id?` | none |
| `report_project` | `project_id`, `begin`, `end` | `["user"]` |
| `report_activity` | `activity_id`, `begin`, `end` | `["user"]` |
| `report_team` | `team_id`, `begin`, `end` (all team members) | `["user"]` |

```json
{"tool": "report_user", "arguments": {"begin": "2026-01-01", "end": "2026-03-31", "group_by": ["month", "project"]}}
{"tool": "report_user", "arguments": {"begin": "2026-01-05", "end": "2026-01-11", "detail": true}}
{"tool": "report_project", "arguments": {"project_id": 12, "begin": "2026-01-01", "end": "2026-01-31", "group_by": ["user", "activity", "week"]}}
{"tool": "report_activity", "arguments": {"activity_id": 30, "begin": "2026-01-01", "end": "2026-12-31", "group_by": ["user", "month"]}}
{"tool": "report_team", "arguments": {"team_id": 4, "begin": "2026-01-01", "end": "2026-01-31", "group_by": ["user", "project", "activity"]}}
```
