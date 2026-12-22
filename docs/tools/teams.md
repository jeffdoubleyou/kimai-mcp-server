# Teams

| Tool | Arguments |
|---|---|
| `team_list` | `term?` (name filter), `page`, `size` |
| `team_get` | `team_id` (members, team leads, assigned customers/projects/activities) |
| `team_create` ✎ | `name`, `members?` = `[{"user": id, "teamlead": bool}]` (Kimai needs ≥1 team lead), `extra?` |
| `team_update` ✎ | `team_id`, `fields` |
| `team_delete` ✎ | `team_id`, `confirm` |
| `team_add_member` ✎ / `team_remove_member` ✎ | `team_id`, `user_id` |

```json
{"tool": "team_create", "arguments": {"name": "Support", "members": [{"user": 1, "teamlead": true}]}}
{"tool": "team_add_member", "arguments": {"team_id": 4, "user_id": 9}}
```
