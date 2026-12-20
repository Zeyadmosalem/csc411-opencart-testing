"""State transition paths that end in Canceled (TC-F6-ST-22, TC-F6-ST-23; REQ-13). HTTP + admin UI.

Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead). The order is placed over HTTP (guest,
flat rate, cash on delivery), then an administrator moves it through the statuses in the admin page, like
tests/system/test_order_workflow_system.py. Stock and coupon use are read from the database after every step.

Product 1000 (stock 5, subtracted on order) and coupon TESTNODATES (10 %, "Uses Per Coupon" set to 1 for
TC-F6-ST-23 and restored afterwards).
"""
import pytest
from playwright.sync_api import expect

from tests.support.checkout_http import place_guest_order
from tests.support.epbva import Shop, sql, sql_value, tc

pytestmark = pytest.mark.system

WIDGET = 1000
SEEDED_STOCK = 5


def _stock():
    return int(sql_value(f"SELECT quantity FROM oc_product WHERE product_id={WIDGET}"))


def _history_rows(order_id):
    return int(sql_value(f"SELECT COUNT(*) FROM oc_coupon_history WHERE order_id={order_id}"))


def _coupon_uses(code):
    return int(sql_value("SELECT COUNT(*) FROM oc_coupon_history h JOIN oc_coupon c "
                         f"ON c.coupon_id=h.coupon_id WHERE c.code='{code}'"))


def _move(admin, order_id, status, settings):
    admin.open_order(order_id)
    before = admin.history_rows().count()
    admin.set_status(status)
    expect(admin.history_rows()).to_have_count(before + 1, timeout=settings.timeout_ms)
    admin.open_order(order_id)
    assert admin.current_status() == status


@tc("TC-F6-ST-22")
def test_pending_processing_canceled_restores_stock_and_removes_coupon_history(
        shop, admin, settings, tc_id):
    assert _stock() == SEEDED_STOCK
    order_id = place_guest_order(shop, WIDGET, 1, coupon="TESTNODATES")
    placed = {"stock": _stock(), "coupon rows": _history_rows(order_id)}
    assert placed == {"stock": SEEDED_STOCK - 1, "coupon rows": 1}, placed  # Pending: stock taken, use recorded

    _move(admin, order_id, "Processing", settings)
    inside = {"stock": _stock(), "coupon rows": _history_rows(order_id)}
    assert inside == placed, f"change inside the processing group altered stock or coupon: {inside}"

    _move(admin, order_id, "Canceled", settings)
    canceled = {"stock": _stock(), "coupon rows": _history_rows(order_id)}
    print(f"TC-F6-ST-22 actual: placed {placed}; Processing {inside}; Canceled {canceled}")
    assert canceled == {"stock": SEEDED_STOCK, "coupon rows": 0}, canceled


@tc("TC-F6-ST-23")
def test_shipped_to_canceled_restores_stock_and_the_coupon_use_is_not_counted(
        shop, admin, settings, tc_id):
    sql("UPDATE oc_coupon SET uses_total=1 WHERE code='TESTNODATES'")
    try:
        assert _stock() == SEEDED_STOCK
        uses_before = _coupon_uses("TESTNODATES")
        order_id = place_guest_order(shop, WIDGET, 1, coupon="TESTNODATES")
        assert (_stock(), _history_rows(order_id)) == (SEEDED_STOCK - 1, 1)
        # With "Uses Per Coupon" 1 the coupon is used up now: a new shopper is refused.
        second = Shop(settings)
        assert "success" in second.add(WIDGET, 1)
        refused = second.coupon("TESTNODATES")
        assert "usage limit" in refused.get("error", ""), refused

        for status in ("Processing", "Shipped"):
            _move(admin, order_id, status, settings)
            assert (_stock(), _history_rows(order_id)) == (SEEDED_STOCK - 1, 1), status

        _move(admin, order_id, "Canceled", settings)
        after = {"stock": _stock(), "coupon rows": _history_rows(order_id),
                 "coupon uses": _coupon_uses("TESTNODATES")}
        accepted_again = Shop(settings)
        assert "success" in accepted_again.add(WIDGET, 1)
        again = accepted_again.coupon("TESTNODATES")
        print(f"TC-F6-ST-23 actual: after Canceled {after}; coupon for a new shopper: {again}")
        assert after == {"stock": SEEDED_STOCK, "coupon rows": 0, "coupon uses": uses_before}, after
        assert "success" in again, f"coupon use still counted after the cancel: {again}"
    finally:
        sql("UPDATE oc_coupon SET uses_total=0 WHERE code='TESTNODATES'")
