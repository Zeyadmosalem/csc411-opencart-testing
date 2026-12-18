import re
from decimal import Decimal

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system

TOLERANCE = Decimal("0.03")
MIN_QTY_PRODUCT_NAME = "CSC411 Minimum Three Pack"


@pytest.mark.req("REQ-05")
def test_update_cart_quantity_recalculates_totals(add_to_cart, cart_page, settings):
    add_to_cart(settings.product_id, 1)
    cart_page.open()
    expect(cart_page.row_for(settings.product_name)).to_have_count(
        1, timeout=settings.timeout_ms
    )
    total_before = cart_page.totals()["Total"]
    cart_page.set_quantity(settings.product_name, 4)
    expect(cart_page.quantity_input(settings.product_name)).to_have_value(
        "4", timeout=settings.timeout_ms
    )
    expected = cart_page.unit_price(settings.product_name) * 4
    assert abs(cart_page.line_total(settings.product_name) - expected) <= TOLERANCE
    assert cart_page.totals()["Total"] > total_before


@pytest.mark.req("REQ-05")
def test_remove_cart_line_empties_cart(add_to_cart, cart_page, settings):
    add_to_cart(settings.product_id, 1)
    cart_page.open()
    expect(cart_page.row_for(settings.product_name)).to_have_count(
        1, timeout=settings.timeout_ms
    )
    cart_page.remove(settings.product_name)
    expect(cart_page.empty_message()).to_be_visible(timeout=settings.timeout_ms)


@pytest.mark.req("REQ-04")
def test_required_option_blocks_add_to_cart_until_chosen_tc_f2_ep_01(
    product_page, cart_page, settings
):
    product_page.open(settings.option_product_id)
    product_page.add_to_cart(1)
    expect(product_page.option_errors().first).to_contain_text(
        re.compile("required", re.IGNORECASE), timeout=settings.timeout_ms
    )
    cart_page.open()
    expect(cart_page.empty_message()).to_be_visible(timeout=settings.timeout_ms)


@pytest.mark.req("REQ-03")
def test_minimum_quantity_warning_blocks_checkout_tc_f3_bva_03(
    add_to_cart, cart_page, checkout_page, settings
):
    if not settings.min_qty_product_id:
        pytest.skip(
            "OC_MIN_QTY_PRODUCT_ID is not set: provide a seeded product whose minimum quantity is above 1"
        )
    # The product page raises the quantity to the minimum, so the warning is
    # produced by lowering the cart quantity to minimum - 1 (TC-F3-BVA-03).
    add_to_cart(settings.min_qty_product_id, 1)
    cart_page.open()
    cart_page.set_quantity(MIN_QTY_PRODUCT_NAME, 2)
    expect(cart_page.minimum_warning().first).to_be_visible(timeout=settings.timeout_ms)
    checkout_page.open()
    expect(checkout_page.page).to_have_url(
        re.compile(r"checkout/cart"), timeout=settings.timeout_ms
    )


@pytest.mark.req("REQ-06")
def test_out_of_stock_blocks_checkout(add_to_cart, checkout_page, settings):
    if not settings.out_of_stock_product_id:
        pytest.skip(
            "OC_OUT_OF_STOCK_PRODUCT_ID is not set: provide a seeded product whose stock is below the cart quantity"
        )
    add_to_cart(settings.out_of_stock_product_id, 1)
    checkout_page.open()
    expect(checkout_page.page).to_have_url(
        re.compile(r"checkout/cart"), timeout=settings.timeout_ms
    )
