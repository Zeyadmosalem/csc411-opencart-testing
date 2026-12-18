#!/usr/bin/env bash
# Confirmation and regression run for DEF-001 (coupon rejected on its end date).
#
#   1. before the fix: the known-defect test fails and the live shop rejects TESTENDSTODAY
#   2. apply patches/DEF-001-coupon-end-date.patch to sut/ and to the running web container
#   3. confirmation: TC-F4-CT-15 passes; the ATDD cases TC-F4-ATDD-01..04 pass over HTTP
#   4. regression: every PHPUnit suite and the other coupon rules over HTTP are unchanged
#   5. restore the unfixed release (sut/ and the container), so other tests keep testing 4.1.0.4
#
# Needs: the Docker environment up and freshly reset (scripts/reset-db.sh), sut/ cloned,
# composer install. Usage: scripts/confirm-def-001.sh [log-file]
set -euo pipefail
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1   # Git Bash on Windows: keep container paths as they are

LOG=${1:-test-results/confirmation/DEF-001-confirmation.txt}
WEB=$(docker compose ps -q web)
DB=$(docker compose ps -q db)
FILE=/var/www/html/catalog/model/marketing/coupon.php
PATCH=patches/DEF-001-coupon-end-date.patch
ORIG=$(mktemp)
mkdir -p "$(dirname "$LOG")"

reload() { docker exec "$WEB" apachectl -k graceful >/dev/null 2>&1; sleep 3; }   # clears PHP OPcache

# Fresh guest session, 1 x product 1003 (100.00) in the cart, then apply the coupon. Prints the JSON answer.
apply_coupon() {
    local jar base=http://localhost:8080/index.php
    jar=$(mktemp)
    curl -s -c "$jar" -b "$jar" "$base?route=common/home&language=en-gb" -o /dev/null
    curl -s -c "$jar" -b "$jar" -X POST "$base?route=checkout/cart.add&language=en-gb" -d "product_id=1003&quantity=1" -o /dev/null
    curl -s -c "$jar" -b "$jar" -X POST "$base?route=extension/opencart/checkout/coupon.save&language=en-gb" -d "coupon=$1"
    rm -f "$jar"
}

phpunit_summary() { vendor/bin/phpunit --colors=never "$@" 2>&1 | grep -E "✔|✘|^(OK|Tests:)" || true; }

{
echo "DEF-001 confirmation and regression run – $(date -u '+%Y-%m-%d %H:%M UTC')"
echo "SUT: OpenCart $(git -C sut describe --tags) (sut/), Docker web image $(docker inspect -f '{{.Config.Image}}' "$WEB")"
echo "Test code: $(git rev-parse --abbrev-ref HEAD) at $(git rev-parse --short HEAD); fix: $PATCH"
echo "TESTENDSTODAY ends $(docker exec "$DB" mysql -uroot -proot opencart -N -e "SELECT date_end FROM oc_coupon WHERE code='TESTENDSTODAY'" 2>/dev/null); server date $(docker exec "$WEB" date -u +%F)"
echo "HTTP checks: guest cart = 1 x product 1003 (subtotal 100.00), POST route=extension/opencart/checkout/coupon.save."
echo "Apache is reloaded after every file swap so PHP OPcache cannot serve the previous code."
echo
echo "== 1. Before the fix =="
echo "-- unit level: vendor/bin/phpunit --group known-defect"
phpunit_summary --group known-defect --testdox
echo "-- system level:"
for c in TESTENDSTODAY TEST10P; do echo "   $c -> $(apply_coupon $c)"; done
echo
echo "== 2. Apply the fix =="
git -C sut apply "../$PATCH" && echo "patch applied to sut/"
docker cp "$WEB:$FILE" "$ORIG" >/dev/null
docker cp sut/upload/catalog/model/marketing/coupon.php "$WEB:$FILE" >/dev/null && reload && echo "patched file copied into the web container, Apache reloaded"
echo
echo "== 3. Confirmation test =="
echo "-- unit level: TC-F4-CT-15"
phpunit_summary --group known-defect --testdox
echo "-- system level: ATDD cases (tests/acceptance/features/coupon_dates.feature)"
echo "   TC-F4-ATDD-01 TESTENDSTODAY   (expect success) -> $(apply_coupon TESTENDSTODAY)"
echo "   TC-F4-ATDD-02 TESTSTARTSTODAY (expect success) -> $(apply_coupon TESTSTARTSTODAY)"
echo "   TC-F4-ATDD-03 TESTEXPIRED     (expect warning) -> $(apply_coupon TESTEXPIRED)"
echo "   TC-F4-ATDD-04 TESTNODATES     (expect success) -> $(apply_coupon TESTNODATES)"
echo
echo "== 4. Regression run with the fix =="
echo "-- every PHPUnit suite:"
phpunit_summary
echo "-- other coupon rules over HTTP must be unchanged:"
for c in TESTFUTURE TESTDISABLED TESTUSEDUP TESTLOGIN; do echo "   $c (expect warning) -> $(apply_coupon $c)"; done
for c in TEST10P TESTMIN100; do echo "   $c (expect success: 100.00 meets the minimum) -> $(apply_coupon $c)"; done
echo
echo "== 5. Restore the unfixed release =="
docker cp "$ORIG" "$WEB:$FILE" >/dev/null && reload && echo "original file restored in the web container, Apache reloaded"
git -C sut apply -R "../$PATCH" && echo "patch removed from sut/ ($(git -C sut status --porcelain | wc -l | tr -d ' ') changed files)"
echo "   TESTENDSTODAY -> $(apply_coupon TESTENDSTODAY)   (the defect is back: 4.1.0.4 itself is unfixed)"
} 2>&1 | tee "$LOG"
rm -f "$ORIG"
