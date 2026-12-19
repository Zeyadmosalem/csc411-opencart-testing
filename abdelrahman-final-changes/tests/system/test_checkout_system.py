import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system


@pytest.mark.req("REQ-11")
def test_checkout_with_empty_cart_redirects_to_cart_tc_f5_ep_01(checkout_page, settings):
    checkout_page.open()
    expect(checkout_page.page).to_have_url(
        re.compile(r"checkout/cart"), timeout=settings.timeout_ms
    )


@pytest.mark.req("REQ-11")
@pytest.mark.req("REQ-12")
def test_guest_checkout_places_order_and_empties_cart_tc_f5_ep_10(
    add_to_cart, checkout_page, cart_page, guest_details, settings
):
    add_to_cart(settings.product_id, 1)
    checkout_page.place_guest_order(guest_details)
    expect(checkout_page.success_heading()).to_contain_text(
        re.compile("order has been placed", re.IGNORECASE), timeout=settings.timeout_ms
    )
    cart_page.open()
    expect(cart_page.empty_message()).to_be_visible(timeout=settings.timeout_ms)


@pytest.mark.req("REQ-12")
def test_new_order_has_pending_status_in_admin_tc_f6_st_00(
    add_to_cart, checkout_page, admin, guest_details, settings
):
    add_to_cart(settings.product_id, 1)
    checkout_page.place_guest_order(guest_details)
    order_id = admin.latest_order_id()
    admin.open_order(order_id)
    assert admin.current_status() == "Pending"
