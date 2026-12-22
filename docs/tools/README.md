# Tool reference

Conventions: IDs are integers; dates are `YYYY-MM-DD` (or ISO datetime) in the Kimai user's timezone; list tools
return `{items, page, total_pages, total}`; write tools need `READ_ONLY=false`; delete tools need `confirm=true`.
`fields` / `extra` arguments take any additional Kimai API field (see the Kimai REST docs / `/api/doc`).

| Area | Tools |
|---|---|
| [Customers](customers.md) | `customer_list` `customer_get` `customer_create` `customer_update` `customer_delete` |
| [Projects](projects.md) | `project_list` `project_get` `project_create` `project_update` `project_delete` |
| [Activities](activities.md) | `activity_list` `activity_get` `activity_create` `activity_update` `activity_delete` |
| [Users](users.md) | `user_list` `user_get` `user_me` `user_create` `user_update` `user_set_enabled` |
| [Teams](teams.md) | `team_list` `team_get` `team_create` `team_update` `team_delete` `team_add_member` `team_remove_member` |
| [Timesheets](timesheets.md) | `timesheet_list` `timesheet_get` `timesheet_recent` `timesheet_active` `timesheet_create` `timesheet_start` `timesheet_stop` `timesheet_update` `timesheet_delete` |
| [Reports](reports.md) | `report_user` `report_project` `report_activity` `report_team` |

Errors from Kimai surface as `Kimai API error <status>: <message>` including per-field validation problems.
