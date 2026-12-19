"""EP: checkout conditions (TC-F5-EP-01 to 10; REQ-11). HTTP.

Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead). Each step of the checkout page is
replayed as its own request (tests/support/checkout_http.py). "No order created" is the row count of
oc_order, which also counts the "missing" orders (status 0) that the confirm step creates once every
condition is met, so a blocked checkout must leave the count untouched.

Settings the cases depend on (values found at run time, restored afterwards):
  config_checkout_payment_address  (Payment Address Required)  absent = off in the seeded database
  config_checkout_id               (Checkout Terms)             0 = no terms page in the seeded database
  config_stock_checkout            (Stock Checkout)             0 = off
"""
import pytest

from tests.support.checkout_http import (
    Checkout, order_count, placed_order_count, restore_setting, set_setting)
from tests.support.epbva import sql_value, tc

TAXABLE, MIN3, WIDGET, SOLD_OUT = 1003, 1001, 1000, 1004
TERMS_PAGE = 4  # information page "Terms & Conditions"
UK, NO_ZONE = 222, 0  # the checkout form preselects the store country and no zone


def _redirects_to_cart(answer):
    return "checkout/cart" in str(answer.get("redirect", ""))


def _no_order_created(co, before):
    """The confirm step is refused (disabled button), the payment cannot be confirmed, no row added."""
    assert not co.confirm_enabled(co.confirm_html())
    assert "error" in co.cod_confirm()
    assert order_count() == before


# ----------------------------------------------------------------- cart conditions
@tc("TC-F5-EP-01")
def test_empty_cart_redirects_and_creates_no_order(shop, tc_id):
    co = Checkout(shop)
    before = order_count()
    page = co.page()
    assert page.status_code in (301, 302) and "checkout/cart" in page.headers["Location"]
    assert shop.cart().empty  # the empty-cart page
    assert _redirects_to_cart(co.register())
    _no_order_created(co, before)


def _min_qty_cart(shop):
    assert "success" in shop.add(MIN3, 3)
    shop.edit(shop.cart().line("CSC411 Minimum Three Pack").key, 2)
    assert "Minimum order amount" in shop.cart().line("CSC411 Minimum Three Pack").warning


def _over_stock_cart(shop):
    assert sql_value("SELECT value FROM oc_setting WHERE `key`='config_stock_checkout'") == "0"
    assert "success" in shop.add(WIDGET, 1)
    shop.edit(shop.cart().line("CSC411 Limited Stock Widget").key, 6)
    assert shop.cart().line("CSC411 Limited Stock Widget").out_of_stock


def _sold_out_cart(shop):
    assert "success" in shop.add(SOLD_OUT, 1)
    assert shop.cart().line("CSC411 Sold Out Gadget").out_of_stock


@pytest.mark.parametrize("build", [
    pytest.param(_min_qty_cart, id="TC-F5-EP-02"),
    pytest.param(_over_stock_cart, id="TC-F5-EP-03"),
    pytest.param(_sold_out_cart, id="TC-F5-EP-04"),
])
def test_cart_condition_blocks_every_checkout_step(shop, build):
    build(shop)
    co = Checkout(shop)
    before = order_count()
    page = co.page()
    assert page.status_code in (301, 302) and "checkout/cart" in page.headers["Location"]
    for name, answer in (("register", co.register()), ("shipping_quote", co.shipping_quote()),
                         ("shipping_save", co.shipping_save()), ("payment_methods", co.payment_methods()),
                         ("payment_save", co.payment_save())):
        assert _redirects_to_cart(answer), f"{name} was not blocked: {answer}"
    _no_order_created(co, before)


# --------------------------------------------------------------- address conditions
@tc("TC-F5-EP-05")
def test_missing_payment_address_gives_field_errors(shop, tc_id):
    found = set_setting("config_checkout_payment_address", "1")
    try:
        assert "success" in shop.add(TAXABLE, 1)
        co = Checkout(shop)
        before = order_count()
        answer = co.register(address_match=1, payment_country_id=UK, payment_zone_id=NO_ZONE,
                             payment_address_1="", payment_city="", payment_postcode="")
        print(f"TC-F5-EP-05 setting found: config_checkout_payment_address={found!r}; actual {answer}")
        assert "success" not in answer
        assert {"payment_address_1", "payment_city", "payment_zone"} <= set(answer["error"]), answer
        assert "error" in co.shipping_quote()  # the checkout does not continue
        assert "error" in co.payment_methods()
        _no_order_created(co, before)
    finally:
        restore_setting("config_checkout_payment_address", found)


@tc("TC-F5-EP-06")
def test_missing_shipping_address_gives_field_errors(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    co = Checkout(shop)
    before = order_count()
    answer = co.register(address_match=0, shipping_country_id=UK, shipping_zone_id=NO_ZONE,
                         shipping_address_1="", shipping_city="", shipping_postcode="")
    print(f"TC-F5-EP-06 actual {answer}")
    assert "success" not in answer
    assert {"shipping_address_1", "shipping_city", "shipping_zone"} <= set(answer["error"]), answer
    assert "error" in co.shipping_quote()
    assert "error" in co.payment_methods()
    _no_order_created(co, before)


# ------------------------------------------------------ shipping and payment method
@tc("TC-F5-EP-07")
def test_shipping_method_not_chosen_is_refused(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    co = Checkout(shop)
    before = order_count()
    assert "success" in co.register()
    assert "shipping_methods" in co.shipping_quote()  # a method is on offer, the shopper chooses none
    answer = co.shipping_save(None)
    print(f"TC-F5-EP-07 actual {answer}")
    assert "Shipping method required" in answer.get("error", ""), answer
    assert "Shipping method required" in co.payment_methods().get("error", "")
    assert "error" in co.payment_save()
    _no_order_created(co, before)


@tc("TC-F5-EP-08")
def test_payment_method_not_chosen_is_refused(shop, tc_id):
    assert "success" in shop.add(TAXABLE, 1)
    co = Checkout(shop)
    before = order_count()
    assert "success" in co.register()
    assert "shipping_methods" in co.shipping_quote()
    assert "success" in co.shipping_save()
    assert "payment_methods" in co.payment_methods()  # a method is on offer, the shopper chooses none
    answer = co.payment_save(None)
    print(f"TC-F5-EP-08 actual {answer}")
    assert "Payment method required" in answer.get("error", ""), answer
    _no_order_created(co, before)


# ------------------------------------------------------------------------ terms
@tc("TC-F5-EP-09")
def test_terms_not_accepted_blocks_the_confirm_step(shop, tc_id):
    found = set_setting("config_checkout_id", str(TERMS_PAGE))
    try:
        assert "success" in shop.add(TAXABLE, 1)
        co = Checkout(shop)
        assert 'id="input-checkout-agree"' in shop.session.get(
            shop.settings.store_url("checkout/checkout")).text  # the terms box is on the page
        before = order_count()
        steps = co.all_steps_valid(terms=False)
        for name in ("register", "shipping_save", "payment_save"):
            assert "success" in steps[name], (name, steps[name])
        page = steps["confirm_html"]
        print(f"TC-F5-EP-09 setting found: config_checkout_id={found!r}; Confirm button enabled: "
              f"{co.confirm_enabled(page)}; message naming the terms in the confirm step: "
              f"{'terms' in page.lower() or 'agree' in page.lower()}")
        assert not co.confirm_enabled(page)
        assert "error" in co.cod_confirm()
        assert order_count() == before
        # Ticking the box is the only change needed: the terms are the cause of the refusal.
        co.agree(True)
        assert co.confirm_enabled(co.confirm_html())
    finally:
        restore_setting("config_checkout_id", found)


# ---------------------------------------------------------------------- control
@tc("TC-F5-EP-10")
def test_all_conditions_met_places_a_pending_order(shop, tc_id):
    found = set_setting("config_checkout_id", str(TERMS_PAGE))
    try:
        assert "success" in shop.add(TAXABLE, 1)
        co = Checkout(shop)
        placed_before = placed_order_count()
        steps = co.all_steps_valid(terms=True)
        assert co.confirm_enabled(steps["confirm_html"]), steps
        answer = co.cod_confirm()
        assert "checkout/success" in answer.get("redirect", ""), answer
        assert placed_order_count() == placed_before + 1
        order_id = sql_value("SELECT MAX(order_id) FROM oc_order")
        status = sql_value(
            "SELECT os.name FROM oc_order o JOIN oc_order_status os "
            f"ON os.order_status_id=o.order_status_id AND os.language_id=1 WHERE o.order_id={order_id}")
        print(f"TC-F5-EP-10 actual: order {order_id} placed, status {status}")
        assert status == "Pending"
        shop.session.get(answer["redirect"])  # the success page empties the cart (REQ-12)
        assert shop.cart().empty
    finally:
        restore_setting("config_checkout_id", found)
