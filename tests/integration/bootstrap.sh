#!/usr/bin/env bash
# Creates an API token for the disposable test Kimai and writes .env.test (git-ignored).
set -euo pipefail
cd "$(dirname "$0")/../.."
TOKEN="test-$(openssl rand -hex 16)"
docker compose -f docker-compose.test.yml exec -T db mysql -ukimai -pkimai kimai 2>/dev/null \
  -e "INSERT INTO kimai2_access_token (user_id, token, name) VALUES (1, '$TOKEN', 'mcp-test');"
cat > .env.test <<ENV
KIMAI_BASE_URL=http://127.0.0.1:18001
KIMAI_API_TOKEN=$TOKEN
READ_ONLY=false
ENV
echo ".env.test written"
