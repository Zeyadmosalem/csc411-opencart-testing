"""Decision table: guest shopper and a coupon with "Uses Per Customer" (TC-F4-DT-20; REQ-07e). HTTP.

Decision of the test lead, 19 Dec 2026 (decision-table.md section 6): REQ-07(e) counts the uses of "the
customer", and a guest has no customer account, so a guest has no uses and is not blocked by the
per-customer limit. Oracle recorded from the run on 19 Dec 2026: the shop accepts the coupon and
applies the discount. TESTONCEPERCUST: limit 1 use per customer, login not required; customer 1000
has already used it (that is TC-F4-DT-09, rejected when logged in).
"""
from tests.support.epbva import tc

TAXABLE = 1003  # sub-total 100.00 before tax


@tc("TC-F4-DT-20")
def test_guest_is_not_blocked_by_uses_per_customer(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    response = shop.coupon("TESTONCEPERCUST")
    cart = shop.cart()
    assert "success" in response, f"expected accepted for a guest, got {response}"
    assert cart.totals["Sub-Total"] == 100.00
    assert cart.coupon_discount() == -10.00, cart.totals
