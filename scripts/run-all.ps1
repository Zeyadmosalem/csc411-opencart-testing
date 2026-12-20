# ONE COMMAND for the whole automated functional suite (spec part G), Windows version of
# scripts/run-all.sh. Run from any folder:
#
#   powershell -ExecutionPolicy Bypass -File scripts\run-all.ps1 [-PhpunitOnly]
#
# (-ExecutionPolicy Bypass is needed in Windows PowerShell 5.1, whose default policy blocks
# local scripts; PowerShell 7 can run .\scripts\run-all.ps1 directly.)
#
# Same steps as run-all.sh: Docker up, database reset, PHPUnit stages in the "tests"
# container (doubles -> component -> tdd -> integration, then known-defect report-only),
# then the pytest suites CI runs, with its seed variables (OC_BASE_URL, default http://localhost:8080). Logs: test-results\<UTC date_time>\.
param([switch]$PhpunitOnly)
$ErrorActionPreference = 'Continue'
Set-Location (Join-Path $PSScriptRoot '..')

$stamp = (Get-Date).ToUniversalTime().ToString('yyyy-MM-dd_HHmmss')
$out = "test-results/$stamp"
New-Item -ItemType Directory -Force $out | Out-Null
Write-Host "Logs: $out"
git diff --quiet HEAD -- . ':!test-results'
$dirty = if ($LASTEXITCODE -ne 0) { ' + uncommitted changes' } else { '' }
"Run $stamp UTC on $(git rev-parse --abbrev-ref HEAD) at $(git rev-parse --short HEAD)$dirty" | Set-Content "$out/run-info.txt"

Write-Host '==> 1. Docker environment'
cmd /c "docker compose up -d --build --wait > $out/docker.txt 2>&1"
if ($LASTEXITCODE -ne 0) { Write-Host "Docker environment did not start (see $out/docker.txt)"; exit 1 }
cmd /c "docker compose --profile tools build tests >> $out/docker.txt 2>&1"
if ($LASTEXITCODE -ne 0) { Write-Host "tests image did not build (see $out/docker.txt)"; exit 1 }

Write-Host '==> 2. Reset the database'
$resetLog = & (Join-Path $PSScriptRoot 'reset-db.ps1') *>&1
$resetOk = $?
$resetLog | Out-File -Encoding utf8 "$out/reset.txt"
if (-not $resetOk) { Write-Host "Reset failed (see $out/reset.txt)"; exit 1 }

Write-Host '==> 3. PHPUnit stages'
docker compose run --rm -T tests bash scripts/phpunit-stages.sh $out
$status = $LASTEXITCODE

Write-Host '==> 4. System and acceptance tests (pytest)'
$pyTests = Get-ChildItem -Path tests/system, tests/acceptance -Recurse -Filter 'test_*.py' -ErrorAction SilentlyContinue
$xfails = @()
cmd /c "python -c ""import pytest, pytest_bdd, playwright, requests"" >nul 2>&1"
$hasPyDeps = ($LASTEXITCODE -eq 0)
if ($PhpunitOnly) {
    $line = 'system/acceptance  SKIP  -PhpunitOnly'
} elseif ($status -ne 0) {
    $line = 'system/acceptance  SKIP  a required PHPUnit stage failed'
} elseif ($pyTests -and -not $hasPyDeps) {
    $line = 'system/acceptance  FAIL  Python test packages missing: pip install -r requirements.txt, then python -m playwright install chromium (or run with -PhpunitOnly)'
    $status = 1
} elseif ($pyTests) {
    if (-not $env:OC_BASE_URL) { $env:OC_BASE_URL = 'http://localhost:8080' }
    if (-not $env:OC_ADMIN_PASSWORD) { $env:OC_ADMIN_PASSWORD = 'admin123' }
    # Same seeded products and coupons as the CI system job (.github/workflows/ci.yml), so nothing skips.
    if (-not $env:OC_MIN_QTY_PRODUCT_ID) { $env:OC_MIN_QTY_PRODUCT_ID = '1001' }
    if (-not $env:OC_OUT_OF_STOCK_PRODUCT_ID) { $env:OC_OUT_OF_STOCK_PRODUCT_ID = '1004' }
    if (-not $env:OC_COUPON_VALID) { $env:OC_COUPON_VALID = 'TEST10P' }
    if (-not $env:OC_COUPON_EXPIRED) { $env:OC_COUPON_EXPIRED = 'TESTEXPIRED' }
    cmd /c "python -m pytest tests/system tests/acceptance tests/http_integration tests/test_framework_smoke.py -o xfail_strict=true -rxs --junitxml=$out/system-acceptance.xml > $out/system-acceptance.txt 2>&1"
    $pyExit = $LASTEXITCODE
    $last = (Get-Content "$out/system-acceptance.txt" -Tail 1)
    if ($pyExit -eq 0) { $line = "system/acceptance  PASS  $last" } else { $line = "system/acceptance  FAIL  $last"; $status = 1 }
    $xfails = Get-Content "$out/system-acceptance.txt" | Where-Object { $_ -like 'XFAIL *' } | ForEach-Object { '  ' + $_.Substring(0, [Math]::Min(110, $_.Length)) }
} else {
    $line = 'system/acceptance  SKIP  no pytest tests in tests/system or tests/acceptance yet'
}
Write-Host $line
Add-Content "$out/summary.txt" $line
if ($xfails) { $xfails | ForEach-Object { Write-Host $_; Add-Content "$out/summary.txt" $_ } }

Write-Host ''
Write-Host "Summary ($out/summary.txt):"
Get-Content "$out/summary.txt"
if ($status -eq 0) { Write-Host 'RESULT: PASS' } else { Write-Host 'RESULT: FAIL' }
exit $status
