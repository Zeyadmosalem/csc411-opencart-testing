"""Decision table R1, REQ-08 amounts: fixed-amount and free-shipping coupons (TC-F4-DT-15 to 19). HTTP.

Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead). Seed: TESTFIXED20 (fixed 20.00),
TESTFREESHIP (free shipping, 0 % discount). Cart: product 1003 (100.00, taxable) and product 1000 (50.00).
A fresh session per case, because a session holds one coupon at a time.
"""
from tests.support.checkout_http import Checkout, parse_totals
from tests.support.epbva import Shop, sql, tc

TAXABLE, WIDGET = 1003, 1000
UK, LONDON = 222, 3563  # default store country: the shop's own tax rules (VAT 20 %, Eco Tax 2.00) apply


def _accepted(response):
    assert "success" in response, f"expected accepted, got {response}"


def _checkout_totals(shop, coupon=None, **address):
    """Product 1003 x 1, optional coupon, guest checkout up to the confirm step; returns the totals."""
    assert "success" in shop.add(TAXABLE, 1)
    if coupon:
        _accepted(shop.coupon(coupon))
    co = Checkout(shop)
    assert "success" in co.register(**address)
    assert "shipping_methods" in co.shipping_quote()
    assert "success" in co.shipping_save()
    assert "payment_methods" in co.payment_methods()
    assert "success" in co.payment_save()
    page = co.confirm_html()
    assert co.confirm_enabled(page), "confirm step refused"
    return parse_totals(page)


@tc("TC-F4-DT-15")
def test_fixed_coupon_takes_off_its_amount(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    _accepted(shop.coupon("TESTFIXED20"))
    cart = shop.cart()
    assert cart.totals["Sub-Total"] == 100.00, cart.totals
    assert cart.coupon_discount() == -20.00, cart.totals
    assert cart.totals["Total"] == 98.00, cart.totals  # 100 - 20 + VAT 16.00 + Eco Tax 2.00


@tc("TC-F4-DT-16")
def test_fixed_coupon_is_one_amount_for_the_whole_cart(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    assert "success" in shop.add(WIDGET, 1)
    _accepted(shop.coupon("TESTFIXED20"))
    cart = shop.cart()
    assert cart.totals["Sub-Total"] == 150.00, cart.totals
    assert cart.coupon_discount() == -20.00, f"one discount in total, not 20.00 per product: {cart.totals}"
    # Spread over the products: 20.00 x 100/150 = 13.33 comes off the taxable product, so VAT is
    # 20 % of 86.67 = 17.33 (product 1000 carries no tax).
    assert cart.totals["VAT (20%)"] == 17.33, cart.totals


@tc("TC-F4-DT-17")
def test_fixed_coupon_larger_than_the_cart_never_goes_below_zero(shop, tc_id):
    sql("UPDATE oc_coupon SET discount=150 WHERE code='TESTFIXED20'")
    try:
        assert "success" in shop.add(TAXABLE, 1)
        _accepted(shop.coupon("TESTFIXED20"))
        cart = shop.cart()
    finally:
        sql("UPDATE oc_coupon SET discount=20 WHERE code='TESTFIXED20'")
    assert cart.totals["Sub-Total"] == 100.00, cart.totals
    discount = cart.coupon_discount()
    assert discount >= -100.00, f"discount larger than the eligible sub-total: {cart.totals}"
    assert cart.totals["Sub-Total"] + discount >= 0, cart.totals
    assert cart.totals["Total"] >= 0, cart.totals
    print(f"TC-F4-DT-17 actual: discount {discount}, totals {cart.totals}")
    assert discount == -100.00  # recorded actual: the cap is the eligible sub-total


@tc("TC-F4-DT-18")
def test_free_shipping_coupon_removes_the_shipping_charge(shop, tc_id):
    """Net effect (REQ-08): with the coupon the order costs exactly the shipping price less.

    Recorded actual presentation (decision D-1 of the test lead, 19 Dec 2026): OpenCart keeps the
    "Flat Shipping Rate 5.00" line and adds a coupon line "-5.00" next to it. The test lead decided that this
    offsetting line counts as removing the shipping charge, so the customer pays no shipping (Pass, no defect).
    """
    without = _checkout_totals(shop)
    with_coupon = _checkout_totals(Shop(shop.settings), "TESTFREESHIP")
    assert without["Flat Shipping Rate"] == 5.00, without
    assert with_coupon["Coupon (TESTFREESHIP)"] == -5.00, with_coupon
    shipping_net = with_coupon["Flat Shipping Rate"] + with_coupon["Coupon (TESTFREESHIP)"]
    assert shipping_net == 0.00, with_coupon
    assert round(without["Total"] - with_coupon["Total"], 2) == 5.00, (without, with_coupon)
    print(f"TC-F4-DT-18 actual: without {without}; with TESTFREESHIP {with_coupon}")


@tc("TC-F4-DT-18")
def test_free_shipping_coupon_with_a_uk_address_removes_price_and_vat_but_not_eco_tax(shop, tc_id):
    """Same case with a UK delivery address, where the shop's tax rules apply to the shipping too.

    Recorded actual, registered as defect DEF-004 by the test lead on 19 Dec 2026 (decision C-1; not fixed):
    the coupon takes off the shipping price (5.00) and its VAT (1.00) but the fixed Eco Tax rate on the
    shipping (2.00) stays: the order costs 6.00 less, not 8.00. The coupon code only reverses
    percentage-type tax rates.
    """
    uk = dict(shipping_country_id=UK, shipping_zone_id=LONDON, payment_country_id=UK, payment_zone_id=LONDON)
    without = _checkout_totals(shop, **uk)
    with_coupon = _checkout_totals(Shop(shop.settings), "TESTFREESHIP", **uk)
    saving = round(without["Total"] - with_coupon["Total"], 2)
    print(f"TC-F4-DT-18 (UK) actual: without {without}; with {with_coupon}; saving {saving}")
    assert saving == 6.00, (without, with_coupon)  # price 5.00 + VAT 1.00; Eco Tax 2.00 on shipping stays
    assert with_coupon["Eco Tax (-2.00)"] == without["Eco Tax (-2.00)"] == 4.00


@tc("TC-F4-DT-19")
def test_free_shipping_coupon_changes_nothing_else(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    plain = shop.cart().totals
    other = Shop(shop.settings)
    assert "success" in other.add(TAXABLE, 1)
    _accepted(other.coupon("TESTFREESHIP"))
    cart = other.cart()
    assert cart.coupon_discount() is None, f"a discount line on the goods: {cart.totals}"
    assert cart.totals == plain, (plain, cart.totals)  # sub-total, tax and total all unchanged
    assert cart.totals["Sub-Total"] == 100.00
