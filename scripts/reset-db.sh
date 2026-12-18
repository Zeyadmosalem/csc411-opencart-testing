#!/usr/bin/env bash
# Put the OpenCart test environment back to the baseline: base install + seed data.
# Run before every full test run (test plan, section "Environment").
# Usage: scripts/reset-db.sh        (OpenCart must be running: docker compose up -d --wait)
set -euo pipefail
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1

start=$(date +%s)
echo "==> Reloading the database"
docker compose exec -T db sh /usr/local/bin/oc-reset

# Also clears the error log, so after a reset it holds only errors from the
# test run (requests that hit the site mid-reset log harmless "unknown table" errors).
echo "==> Clearing OpenCart cache, sessions and error log"
docker compose exec -T web sh -c \
  'find /var/www/storage/cache /var/www/storage/session /var/www/storage/logs -type f ! -name index.html -delete'

echo "==> Reset done in $(( $(date +%s) - start ))s"
