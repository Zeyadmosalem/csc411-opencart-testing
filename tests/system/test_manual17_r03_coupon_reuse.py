"""Risk R-03: the same coupon on two real orders in a row (REQ-07e, REQ-12, REQ-13). HTTP + admin UI.

Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead). Not a catalogue row: it is the "system case for
R-03" named in the completion report ("Known gaps at submission", row 4) and in the risk register (R-03:
"two orders in a row with a '1 use per customer' coupon; check coupon history after Cancel").

Customer 1001 (Second Customer, seeded, has not used TESTONCEPERCUST) is logged in; the coupon allows 1 use per
customer. Order 1 is placed with the coupon, order 2 with the same coupon must be refused, and after an
administrator cancels order 1 the coupon must be accepted again.
"""
import pytest
from playwright.sync_api import expect

from tests.support.checkout_http import Checkout, parse_totals
from tests.support.epbva import Shop, sql_value

pytestmark = pytest.mark.system

CUSTOMER = ("second.customer@example.com", "Test@1234")
ADDRESS_ID, PRODUCT, COUPON = 1001, 1003, "TESTONCEPERCUST"
REFUSED = "invalid, expired or reached its usage limit"


def _uses():
    return int(sql_value(
        "SELECT COUNT(*) FROM oc_coupon_history h JOIN oc_coupon c ON c.coupon_id=h.coupon_id "
        f"WHERE c.code='{COUPON}' AND h.customer_id=1001"))


def _shopper(settings):
    shop = Shop(settings)
    assert "redirect" in shop.login(*CUSTOMER)
    return shop


def _place_order(shop):
    """Add the product, apply the coupon, check out with the saved address; returns (coupon answer, totals, order id)."""
    assert "success" in shop.add(PRODUCT, 1)
    answer = shop.coupon(COUPON)
    co = Checkout(shop)
    shop.session.get(shop.settings.store_url("checkout/checkout"))
    assert "success" in co.use_saved_address(ADDRESS_ID)
    assert "shipping_methods" in co.shipping_quote()
    assert "success" in co.shipping_save()
    assert "payment_methods" in co.payment_methods()
    assert "success" in co.payment_save()
    page = co.confirm_html()
    assert co.confirm_enabled(page)
    totals = parse_totals(page)
    done = co.cod_confirm()
    assert "checkout/success" in done.get("redirect", ""), done
    shop.session.get(done["redirect"])  # the success page empties the cart
    return answer, totals, int(sql_value("SELECT MAX(order_id) FROM oc_order"))


def test_r03_same_coupon_on_two_orders_in_a_row(settings, admin):
    assert _uses() == 0
    first_answer, first_totals, first_id = _place_order(_shopper(settings))
    assert "success" in first_answer, first_answer
    assert first_totals["Coupon (TESTONCEPERCUST)"] == -10.00, first_totals
    assert _uses() == 1  # the use is recorded when the order is confirmed

    second_answer, second_totals, second_id = _place_order(_shopper(settings))
    print(f"R-03 actual: order {first_id} totals {first_totals}; order {second_id}: coupon answer "
          f"{second_answer}, totals {second_totals}; coupon uses of the customer: {_uses()}")
    assert REFUSED in second_answer.get("error", ""), second_answer  # 1 use per customer: refused
    assert "Coupon (TESTONCEPERCUST)" not in second_totals, second_totals
    assert _uses() == 1  # the second order did not add a use

    admin.open_order(first_id)
    before = admin.history_rows().count()
    admin.set_status("Canceled")
    expect(admin.history_rows()).to_have_count(before + 1, timeout=settings.timeout_ms)
    assert _uses() == 0  # coupon history removed by the cancel

    third = _shopper(settings)
    assert "success" in third.add(PRODUCT, 1)
    assert "success" in third.coupon(COUPON), "the coupon use is still counted after the cancel"
