#!/usr/bin/env bash
# ONE COMMAND for the whole automated functional suite (spec part G):
#
#   scripts/run-all.sh            (Windows: powershell -ExecutionPolicy Bypass -File scripts\run-all.ps1)
#
# 1. starts the Docker test environment (OpenCart + MySQL) and waits until it is healthy
# 2. resets the database to the seed (scripts/reset-db.sh)
# 3. runs the PHPUnit stages in the "tests" container, stopping at the first failing one:
#    doubles -> component -> tdd -> integration (then known-defect, report only)
# 4. runs the pytest system and acceptance tests (tests/system, tests/acceptance) if there are any
#
# Logs: test-results/<UTC date_time>/ (one .txt, .xml and -testdox.txt per stage, summary.txt and
# run-info.txt with the commit that was tested).
# Exit code 0 only when every required stage passed. Needs only Docker (and Python for step 4).
set -uo pipefail
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1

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
if [ $status -ne 0 ]; then
    echo "system/acceptance  SKIP  a required PHPUnit stage failed" | tee -a "$OUT/summary.txt"
elif find tests/system tests/acceptance -name 'test_*.py' 2>/dev/null | grep -q .; then
    if python3 -c '' >/dev/null 2>&1; then PY=python3; else PY=python; fi
    if "$PY" -m pytest tests/system tests/acceptance --junitxml="$OUT/system-acceptance.xml" > "$OUT/system-acceptance.txt" 2>&1; then
        echo "system/acceptance  PASS  $(tail -1 "$OUT/system-acceptance.txt")" | tee -a "$OUT/summary.txt"
    else
        echo "system/acceptance  FAIL  $(tail -1 "$OUT/system-acceptance.txt")" | tee -a "$OUT/summary.txt"
        status=1
    fi
else
    echo "system/acceptance  SKIP  no pytest tests in tests/system or tests/acceptance yet" | tee -a "$OUT/summary.txt"
fi

echo
echo "Summary ($OUT/summary.txt):"
cat "$OUT/summary.txt"
[ $status -eq 0 ] && echo "RESULT: PASS" || echo "RESULT: FAIL"
exit $status
