#!/usr/bin/env bash
# Runs the PHPUnit stages in order and stops at the first required stage that fails.
# Called by scripts/run-all.sh and scripts/run-all.ps1 INSIDE the "tests" container
# (docker compose run --rm tests bash scripts/phpunit-stages.sh <output-folder>).
#
# Required stages: doubles -> component -> tdd -> integration.
# Report-only stage: known-defect (tests that reproduce logged defects; they fail on purpose).
# For every stage: <stage>.txt (console), <stage>.xml (JUnit) and <stage>-testdox.txt.
set -uo pipefail
cd /app

OUT=${1:?usage: phpunit-stages.sh <output-folder>}
mkdir -p "$OUT"

# First run on a fresh clone: get the system under test and PHPUnit inside the container.
if [ ! -d sut/upload ]; then
    echo "==> sut/ missing: cloning OpenCart 4.1.0.4"
    git clone --quiet --branch 4.1.0.4 --depth 1 https://github.com/opencart/opencart.git sut
fi
if [ ! -x vendor/bin/phpunit ]; then
    echo "==> vendor/ missing: composer install"
    composer install --no-interaction --no-progress --quiet
fi

run_stage() {   # name, label-if-pass, label-if-fail, extra phpunit options...
    local name=$1 ok=$2 ko=$3; shift 3
    vendor/bin/phpunit --colors=never "$@" \
        --log-junit "$OUT/$name.xml" --testdox-text "$OUT/$name-testdox.txt" > "$OUT/$name.txt" 2>&1
    local status=$?
    local result
    result=$(grep -E '^(OK|Tests:|No tests executed)' "$OUT/$name.txt" | tail -1)
    printf '%-13s %-5s %s\n' "$name" "$([ $status -eq 0 ] && echo "$ok" || echo "$ko")" "$result" | tee -a "$OUT/summary.txt"
    return $status
}

: > "$OUT/summary.txt"
for stage in doubles component tdd integration; do
    if ! run_stage "$stage" PASS FAIL --testsuite "$stage"; then
        echo "Stage '$stage' failed: later stages were not run. Details: $OUT/$stage.txt" | tee -a "$OUT/summary.txt"
        exit 1
    fi
done

# Report only: these reproduce open defects (DEF-001, DEF-002) and are expected to fail until fixed.
# XFAIL = failed as expected (defect still there); XPASS = now passes (defect fixed: remove the group).
run_stage known-defect XPASS XFAIL --group known-defect || true
exit 0
