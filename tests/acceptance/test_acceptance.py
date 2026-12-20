import re
from decimal import Decimal

import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenario, scenarios, then, when

from tests.support.epbva import reset_db, sql_value

pytestmark = pytest.mark.acceptance

DEF_001 = (
    "DEF-001 / RR-05: coupon rejected on its end date although REQ-07b "
    "makes the end date inclusive"
)

scenarios(
    "features/checkout.feature",
    "features/order_status.feature",
    "features/search.feature",
)


@pytest.mark.req("REQ-07")
@pytest.mark.xfail(strict=True, reason=DEF_001)
@scenario("features/coupon_dates.feature", "A coupon can be used on its last day")
def test_tc_f4_atdd_01_coupon_can_be_used_on_its_last_day():
    pass


@pytest.mark.req("REQ-07")
@scenario("features/coupon_dates.feature", "A coupon can be used on its first day")
def test_tc_f4_atdd_02_coupon_can_be_used_on_its_first_day():
    pass


@pytest.mark.req("REQ-07")
@scenario(
    "features/coupon_dates.feature",
    "A coupon cannot be used the day after its end date",
)
def test_tc_f4_atdd_03_coupon_cannot_be_used_the_day_after_its_end_date():
    pass


@pytest.mark.req("REQ-07")
@scenario("features/coupon_dates.feature", "A coupon without dates can be used on any day")
def test_tc_f4_atdd_04_coupon_without_dates_can_be_used_on_any_day():
    pass


def _product_id(settings, name):
    known = {
        settings.product_name: settings.product_id,
        settings.second_product_name: settings.second_product_id,
        "CSC411 Plain Taxable Item": 1003,  # seeded product of coupon_dates.feature
    }
    if name not in known:
        raise ValueError(f"unknown product {name!r}")
    return known[name]


def _assert_seeded_coupon(code, condition):
    assert code.isalnum(), f"unexpected coupon code {code!r}"
    found = sql_value(f"SELECT COUNT(*) FROM oc_coupon WHERE code='{code}' AND {condition}")
    assert found == "1", f"seeded coupon {code} does not satisfy: {condition}"


def _coupon_discounts(cart_page):
    return [
        value for label, value in cart_page.totals().items() if label.startswith("Coupon")
    ]


@given("the shopper is on the store front page")
def shopper_on_home(page, settings):
    page.goto(settings.store_url("common/home"))


@given(parsers.parse('the shopper has {qty:d} of the product "{name}" in the cart'))
def shopper_has_product_in_cart(add_to_cart, settings, qty, name):
    add_to_cart(_product_id(settings, name), qty)


@given("the test database has been reset")
def database_has_been_reset():
    reset_db()


@given(
    parsers.parse(
        'my cart holds {qty:d} x "{name}" with a subtotal of {subtotal}'
    )
)
def cart_holds_product_with_subtotal(add_to_cart, cart_page, settings, qty, name, subtotal):
    add_to_cart(_product_id(settings, name), qty)
    cart_page.open()
    expect(cart_page.row_for(name)).to_have_count(1, timeout=settings.timeout_ms)
    assert cart_page.totals()["Sub-Total"] == Decimal(subtotal)


@given(
    parsers.parse(
        'the coupon "{code}" gives {rate:d} % off and its end date is today'
    )
)
def coupon_ends_today(code, rate):
    _assert_seeded_coupon(code, f"type='P' AND discount={rate} AND date_end=CURDATE()")


@given(
    parsers.parse(
        'the coupon "{code}" gives {rate:d} % off and its start date is today'
    )
)
def coupon_starts_today(code, rate):
    _assert_seeded_coupon(code, f"type='P' AND discount={rate} AND date_start=CURDATE()")


@given(parsers.parse('the coupon "{code}" ended yesterday'))
def coupon_ended_yesterday(code):
    _assert_seeded_coupon(code, "date_end=CURDATE() - INTERVAL 1 DAY")


@given(parsers.parse('the coupon "{code}" has no start date and no end date'))
def coupon_has_no_dates(code):
    _assert_seeded_coupon(code, "date_start='0000-00-00' AND date_end='0000-00-00'")


@given("the shopper completes a guest checkout")
@when("the shopper completes a guest checkout")
def shopper_completes_checkout(checkout_page, guest_details):
    checkout_page.place_guest_order(guest_details)


@when(parsers.parse('the shopper searches for "{keyword}"'))
def shopper_searches(search_page, keyword):
    search_page.search_from_header(keyword)


@when(parsers.parse('I apply the coupon "{code}"'))
def apply_coupon(cart_page, code):
    cart_page.open()
    cart_page.apply_coupon(code)


@when(parsers.parse('the administrator changes the newest order to "{status}"'))
def administrator_changes_newest_order(admin, status):
    admin.open_order(admin.latest_order_id())
    admin.set_status(status)


@when(parsers.parse('the administrator changes it to "{status}"'))
def administrator_changes_it(admin, status):
    admin.set_status(status)


@then(parsers.parse('the results include the product "{product}"'))
def results_include_product(search_page, settings, product):
    expect(search_page.product_cards().first).to_be_visible(timeout=settings.timeout_ms)
    assert product in search_page.product_names()


@then("the coupon is accepted")
def coupon_is_accepted(cart_page, settings):
    outcome = cart_page.page.locator("#alert .alert-success, #alert .alert-danger").first
    outcome.wait_for(state="visible")
    assert "alert-success" in (outcome.get_attribute("class") or ""), outcome.inner_text()
    expect(cart_page.coupon_row().first).to_be_visible(timeout=settings.timeout_ms)


@then(parsers.parse("the totals show a coupon discount of {amount}"))
def totals_show_coupon_discount(cart_page, amount):
    discounts = _coupon_discounts(cart_page)
    assert len(discounts) == 1, discounts
    assert abs(discounts[0] - Decimal(amount)) <= Decimal("0.01")


@then(parsers.parse('I see the warning "{text}"'))
def warning_is_shown(cart_page, settings, text):
    expect(cart_page.error_alert()).to_contain_text(text, timeout=settings.timeout_ms)


@then("no coupon discount is shown")
def no_coupon_discount(cart_page):
    assert cart_page.coupon_row().count() == 0


@then("the shopper sees the order confirmation")
def shopper_sees_confirmation(checkout_page, settings):
    expect(checkout_page.success_heading()).to_contain_text(
        re.compile("order has been placed", re.IGNORECASE), timeout=settings.timeout_ms
    )


@then(parsers.parse('the store administrator sees the newest order with status "{status}"'))
def administrator_sees_status(admin, status):
    admin.open_order(admin.latest_order_id())
    assert admin.current_status() == status


@then("the order history shows both changes")
def order_history_shows_changes(admin, settings):
    history = admin.page.locator("#history")
    expect(history).to_contain_text("Processing", timeout=settings.timeout_ms)
    expect(history).to_contain_text("Complete", timeout=settings.timeout_ms)
