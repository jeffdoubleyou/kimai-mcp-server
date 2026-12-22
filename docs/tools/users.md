# Users

Users can be **disabled but never deleted** through this server. Most user admin needs Kimai admin permission.

| Tool | Arguments |
|---|---|
| `user_list` | `term?`, `include_disabled=false`, `page`, `size` |
| `user_get` | `user_id` |
| `user_me` | – (owner of the API token; includes preferences) |
| `user_create` ✎ | `username`, `email`, `password`, `language="en"`, `timezone="UTC"`, `roles?` (ROLE_TEAMLEAD, ROLE_ADMIN, ROLE_SUPER_ADMIN; ROLE_USER implicit), `extra?` |
| `user_update` ✎ | `user_id`, `fields` |
| `user_set_enabled` ✎ | `user_id`, `enabled` |

```json
{"tool": "user_me", "arguments": {}}
{"tool": "user_create", "arguments": {"username": "jdoe", "email": "jdoe@example.com", "password": "a-long-password"}}
{"tool": "user_set_enabled", "arguments": {"user_id": 7, "enabled": false}}
```
