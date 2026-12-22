# Activities

| Tool | Arguments |
|---|---|
| `activity_list` | `term?`, `project_id?` (includes global activities), `globals_only=false`, `include_hidden`, `page`, `size` |
| `activity_get` | `activity_id` |
| `activity_create` ✎ | `name`, `project_id?` (omit → global), `extra?` |
| `activity_update` ✎ | `activity_id`, `fields` |
| `activity_delete` ✎ | `activity_id`, `confirm` |

```json
{"tool": "activity_list", "arguments": {"project_id": 12}}
{"tool": "activity_create", "arguments": {"name": "Code review", "project_id": 12}}
{"tool": "activity_create", "arguments": {"name": "Meetings"}}
```
