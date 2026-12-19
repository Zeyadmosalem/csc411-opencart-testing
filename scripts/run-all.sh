#!/usr/bin/env bash
# ONE COMMAND for the whole automated functional suite (spec part G):
#
#   scripts/run-all.sh                  (Windows: powershell -ExecutionPolicy Bypass -File scripts\run-all.ps1)
#   scripts/run-all.sh --phpunit-only   (skip step 4; the CI phpunit-stage job uses this, system tests have their own job)
#
# 1. starts the Docker test environment (OpenCart + MySQL) and waits until it is healthy
# 2. resets the database to the seed (scripts/reset-db.sh)
# 3. runs the PHPUnit stages in the "tests" container, stopping at the first failing one:
#    doubles -> component -> tdd -> integration (then known-defect, report only)
# 4. runs the pytest suites CI runs (tests/system, tests/acceptance, tests/http_integration and the
#    framework smoke test) if there are any, with the same seeded product and coupon variables,
#    against OC_BASE_URL (default http://localhost:8080); needs `pip install -r requirements.txt` and
#    `python -m playwright install chromium` on the host. Known defects (strict xfail) are reported
#    as XFAIL in the same summary and do not fail the run; an unexpected pass does.
#
# Logs: test-results/<UTC date_time>/ (one .txt, .xml and -testdox.txt per stage, summary.txt and
# run-info.txt with the commit that was tested).
# Exit code 0 only when every required stage passed. Needs only Docker (and Python for step 4).
set -uo pipefail
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1
PHPUNIT_ONLY=0
[ "${1:-}" = "--phpunit-only" ] && PHPUNIT_ONLY=1

STAMP=$(date -u +%Y-%m-%d_%H%M%S)
OUT=test-results/$STAMP
mkdir -p "$OUT"
echo "Logs: $OUT"
echo "Run $STAMP UTC on $(git rev-parse --abbrev-ref HEAD) at $(git rev-parse --short HEAD)$(git diff --quiet HEAD -- . ':!test-results' || echo ' + uncommitted changes')" > "$OUT/run-info.txt"

echo "==> 1. Docker environment"
docker compose up -d --build --wait > "$OUT/docker.txt" 2>&1 || { echo "Docker environment did not start (see $OUT/docker.txt)"; exit 1; }
docker compose --profile tools build tests >> "$OUT/docker.txt" 2>&1 || { echo "tests image did not build (see $OUT/docker.txt)"; exit 1; }

echo "==> 2. Reset the database"
bash scripts/reset-db.sh > "$OUT/reset.txt" 2>&1 || { echo "Reset failed (see $OUT/reset.txt)"; exit 1; }

echo "==> 3. PHPUnit stages"
docker compose run --rm -T tests bash scripts/phpunit-stages.sh "$OUT"
status=$?

echo "==> 4. System and acceptance tests (pytest)"
# first interpreter that has the test dependencies (on Windows python3 may be a different install)
PY=""
for cand in python3 python; do
    if "$cand" -c 'import pytest, pytest_bdd, playwright, requests' >/dev/null 2>&1; then PY=$cand; break; fi
done
if [ $PHPUNIT_ONLY -eq 1 ]; then
    echo "system/acceptance  SKIP  --phpunit-only" | tee -a "$OUT/summary.txt"
elif [ $status -ne 0 ]; then
    echo "system/acceptance  SKIP  a required PHPUnit stage failed" | tee -a "$OUT/summary.txt"
elif ! find tests/system tests/acceptance -name 'test_*.py' 2>/dev/null | grep -q .; then
    echo "system/acceptance  SKIP  no pytest tests in tests/system or tests/acceptance yet" | tee -a "$OUT/summary.txt"
elif [ -z "$PY" ]; then
    echo "system/acceptance  FAIL  Python test packages missing: pip install -r requirements.txt, then python -m playwright install chromium (or run with --phpunit-only)" | tee -a "$OUT/summary.txt"
    status=1
else
    export OC_BASE_URL="${OC_BASE_URL:-http://localhost:8080}" OC_ADMIN_PASSWORD="${OC_ADMIN_PASSWORD:-admin123}"
    # Same seeded products and coupons as the CI system job (.github/workflows/ci.yml), so nothing skips.
    export OC_MIN_QTY_PRODUCT_ID="${OC_MIN_QTY_PRODUCT_ID:-1001}" OC_OUT_OF_STOCK_PRODUCT_ID="${OC_OUT_OF_STOCK_PRODUCT_ID:-1004}"
    export OC_COUPON_VALID="${OC_COUPON_VALID:-TEST10P}" OC_COUPON_EXPIRED="${OC_COUPON_EXPIRED:-TESTEXPIRED}"
    if "$PY" -m pytest tests/system tests/acceptance tests/http_integration tests/test_framework_smoke.py -o xfail_strict=true -rxs --junitxml="$OUT/system-acceptance.xml" > "$OUT/system-acceptance.txt" 2>&1; then
        echo "system/acceptance  PASS  $(tail -1 "$OUT/system-acceptance.txt")" | tee -a "$OUT/summary.txt"
    else
        echo "system/acceptance  FAIL  $(tail -1 "$OUT/system-acceptance.txt")" | tee -a "$OUT/summary.txt"
        status=1
    fi
    grep '^XFAIL ' "$OUT/system-acceptance.txt" | cut -c1-110 | sed 's/^/  /' | tee -a "$OUT/summary.txt" || true
fi

echo
echo "Summary ($OUT/summary.txt):"
cat "$OUT/summary.txt"
[ $status -eq 0 ] && echo "RESULT: PASS" || echo "RESULT: FAIL"
exit $status
