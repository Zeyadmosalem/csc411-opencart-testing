"""BVA: coupon minimum total and start/end dates (ep-bva.md sections 6, 7; REQ-07b, REQ-07c). HTTP.

Cart: product 1003 x 1 (subtotal 100.00 before tax). A fresh session per case, because
a session holds one coupon at a time.
"""
import pytest

from tests.support.epbva import sql

TAXABLE = 1003
REJECTED = "invalid, expired or reached its usage limit"
DEF_001 = ("DEF-001 / RR-05 / SA-07: coupon rejected on its end date although REQ-07b "
           "makes the end date inclusive (cause: strtotime(date_end) > now)")


def _cart_with_coupon(shop, code):
    assert "success" in shop.add(TAXABLE, 1)
    response = shop.coupon(code)
    return response, shop.cart()


def _assert_accepted(response, cart):
    assert "success" in response, f"expected accepted, got {response}"
    assert cart.coupon_discount() == -10.00, cart.totals


def _assert_rejected(response, cart):
    assert REJECTED in response.get("error", ""), f"expected rejected, got {response}"
    assert cart.coupon_discount() is None, cart.totals


# --------------------------------------------------- minimum total (BVA 01-03)
@pytest.mark.parametrize("minimum,accepted", [
    pytest.param("100.01", False, id="TC-F4-BVA-01"),
    pytest.param("100.00", True, id="TC-F4-BVA-02"),
    pytest.param("99.99", True, id="TC-F4-BVA-03"),
])
def test_coupon_minimum_total_boundary(shop, minimum, accepted):
    sql(f"UPDATE oc_coupon SET total={minimum} WHERE code='TESTMIN100'")
    try:
        response, cart = _cart_with_coupon(shop, "TESTMIN100")
    finally:
        sql("UPDATE oc_coupon SET total=100 WHERE code='TESTMIN100'")
    assert cart.totals["Sub-Total"] == 100.00
    (_assert_accepted if accepted else _assert_rejected)(response, cart)


# ------------------------------------------------------------ dates (BVA 04-07)
@pytest.mark.parametrize("code,accepted", [
    pytest.param("TESTFUTURE", False, id="TC-F4-BVA-04"),
    pytest.param("TESTSTARTSTODAY", True, id="TC-F4-BVA-05"),
    pytest.param("TESTENDSTODAY", True, id="TC-F4-BVA-06", marks=pytest.mark.xfail(
        strict=True, reason=DEF_001)),
    pytest.param("TESTEXPIRED", False, id="TC-F4-BVA-07"),
])
def test_coupon_date_boundary(shop, code, accepted):
    response, cart = _cart_with_coupon(shop, code)
    (_assert_accepted if accepted else _assert_rejected)(response, cart)
