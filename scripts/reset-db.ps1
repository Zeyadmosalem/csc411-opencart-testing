# Put the OpenCart test environment back to the baseline: base install + seed data.
# Run before every full test run (test plan, section "Environment").
# Usage: scripts\reset-db.ps1        (OpenCart must be running: docker compose up -d --wait)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')

$timer = [Diagnostics.Stopwatch]::StartNew()
Write-Host '==> Reloading the database'
docker compose exec -T db sh /usr/local/bin/oc-reset
if ($LASTEXITCODE -ne 0) { throw 'Database reset failed (is the environment up? docker compose up -d --wait)' }

# Also clears the error log, so after a reset it holds only errors from the
# test run (requests that hit the site mid-reset log harmless "unknown table" errors).
Write-Host '==> Clearing OpenCart cache, sessions and error log'
docker compose exec -T web sh -c 'find /var/www/storage/cache /var/www/storage/session /var/www/storage/logs -type f ! -name index.html -delete'
if ($LASTEXITCODE -ne 0) { throw 'Clearing the cache failed' }

Write-Host ("==> Reset done in {0:N0}s" -f $timer.Elapsed.TotalSeconds)
