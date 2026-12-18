import re

import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenarios, then, when

pytestmark = pytest.mark.acceptance

# Only the three feature files these steps implement; features/coupon_dates.feature
# (ATDD for the coupon end-date fix, TC-F4-ATDD-*) has no step definitions yet.
scenarios(
    "features/checkout.feature",
    "features/order_status.feature",
    "features/search.feature",
)


def _product_id(settings, name):
    known = {
        settings.product_name: settings.product_id,
        settings.second_product_name: settings.second_product_id,
    }
    if name not in known:
        raise ValueError(f"unknown product {name!r}")
    return known[name]


@given("the shopper is on the store front page")
def shopper_on_home(page, settings):
    page.goto(settings.store_url("common/home"))


@given(parsers.parse('the shopper has {qty:d} of the product "{name}" in the cart'))
def shopper_has_product_in_cart(add_to_cart, settings, qty, name):
    add_to_cart(_product_id(settings, name), qty)


@when(parsers.parse('the shopper searches for "{keyword}"'))
def shopper_searches(search_page, keyword):
    search_page.search_from_header(keyword)


@given("the shopper completes a guest checkout")
@when("the shopper completes a guest checkout")
def shopper_completes_checkout(checkout_page, guest_details):
    checkout_page.place_guest_order(guest_details)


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
