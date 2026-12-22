# Customers

| Tool | Arguments | Notes |
|---|---|---|
| `customer_list` | `term?`, `include_hidden=false`, `page=1`, `size=50` | search by text |
| `customer_get` | `customer_id` | |
| `customer_create` ✎ | `name`, `country="US"`, `currency="USD"`, `timezone="UTC"`, `extra?` | |
| `customer_update` ✎ | `customer_id`, `fields` | partial update |
| `customer_delete` ✎ | `customer_id`, `confirm` | also removes its projects/timesheets in Kimai |

✎ = write tool.

```json
{"tool": "customer_list", "arguments": {"term": "acme"}}
{"tool": "customer_create", "arguments": {"name": "Acme Corp", "country": "DE", "currency": "EUR", "timezone": "Europe/Berlin"}}
{"tool": "customer_update", "arguments": {"customer_id": 3, "fields": {"visible": false}}}
{"tool": "customer_delete", "arguments": {"customer_id": 3, "confirm": true}}
```
