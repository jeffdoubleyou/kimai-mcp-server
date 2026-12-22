# Projects

| Tool | Arguments |
|---|---|
| `project_list` | `term?`, `customer_id?`, `include_hidden=false`, `page`, `size` |
| `project_get` | `project_id` |
| `project_create` ✎ | `name`, `customer_id`, `extra?` (start, end, budget, globalActivities, …) |
| `project_update` ✎ | `project_id`, `fields` |
| `project_delete` ✎ | `project_id`, `confirm` |

```json
{"tool": "project_list", "arguments": {"customer_id": 3, "term": "website"}}
{"tool": "project_create", "arguments": {"name": "Website relaunch", "customer_id": 3, "extra": {"globalActivities": true}}}
{"tool": "project_update", "arguments": {"project_id": 12, "fields": {"end": "2026-12-31T23:59:59"}}}
```
