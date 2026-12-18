#!/usr/bin/env bash
# White-box coverage of Coupon::getCoupon() and Cart::getProducts() (statement, branch and
# path coverage with Xdebug), run in the "tests" container so nobody needs Xdebug locally.
#
#   scripts/coverage.sh initial   black-box component tests only (group white-box excluded)
#   scripts/coverage.sh final     all component tests, including the white-box gap tests
#
# Output in coverage/<label>/: html/ (browse index.html), summary.txt (the two functions,
# lines and branches never run), coverage.txt (per class), junit.xml and phpunit.txt.
set -euo pipefail
cd "$(dirname "$0")/.."

LABEL=${1:?usage: scripts/coverage.sh initial|final}
case "$LABEL" in
    initial) FILTER="--exclude-group white-box --exclude-group known-defect" ;;   # replaces the phpunit.xml exclusion, so list both
    final)   FILTER="" ;;
    *) echo "usage: scripts/coverage.sh initial|final" >&2; exit 2 ;;
esac

OUT=coverage/$LABEL
rm -rf "$OUT" && mkdir -p "$OUT"

# Path coverage of getProducts() needs more than PHP's default 128 MB.
docker compose run --rm -T -e XDEBUG_MODE=coverage tests sh -c "
  php -d memory_limit=-1 vendor/bin/phpunit --colors=never --testsuite component $FILTER --path-coverage \
      --coverage-php $OUT/coverage.cov --coverage-html $OUT/html --coverage-text=$OUT/coverage.txt \
      --log-junit $OUT/junit.xml > $OUT/phpunit.txt 2>&1
  php -d memory_limit=-1 scripts/coverage-summary.php $OUT/coverage.cov > $OUT/summary.txt"

grep -E '^(OK|Tests:)' "$OUT/phpunit.txt"
cat "$OUT/summary.txt"
