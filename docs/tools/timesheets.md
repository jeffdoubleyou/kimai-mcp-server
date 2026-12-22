# Timesheets (recording time)

Time is recorded against a **project** (which implies its customer) and an **activity**.

| Tool | Arguments |
|---|---|
| `timesheet_list` | `begin?`, `end?`, `user_id?`, `customer_id?`, `project_id?`, `activity_id?`, `term?`, `active?`, `page`, `size` |
| `timesheet_get` | `timesheet_id` |
| `timesheet_recent` | `size=10` |
| `timesheet_active` | – running timers |
| `timesheet_create` ✎ | `project_id`, `activity_id`, `begin`, `end?` (omit → running), `description?`, `tags?` (comma separated), `billable?`, `user_id?`, `extra?` |
| `timesheet_start` ✎ | `project_id`, `activity_id`, `description?`, `tags?` — timer starting now |
| `timesheet_stop` ✎ | `timesheet_id` |
| `timesheet_update` ✎ | `timesheet_id`, `fields` |
| `timesheet_delete` ✎ | `timesheet_id`, `confirm` |

```json
{"tool": "timesheet_create", "arguments": {"project_id": 12, "activity_id": 30, "begin": "2026-01-05T09:00:00", "end": "2026-01-05T11:30:00", "description": "Design review"}}
{"tool": "timesheet_start", "arguments": {"project_id": 12, "activity_id": 30}}
{"tool": "timesheet_stop", "arguments": {"timesheet_id": 501}}
{"tool": "timesheet_list", "arguments": {"begin": "2026-01-01", "end": "2026-01-31", "project_id": 12}}
```
Recording for another user (`user_id`) requires the matching Kimai permission.
