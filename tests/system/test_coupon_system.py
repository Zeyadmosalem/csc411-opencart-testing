import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system


@pytest.mark.req("REQ-07")
@pytest.mark.req("REQ-08")
def test_valid_coupon_is_applied_and_reduces_total(add_to_cart, cart_page, settings):
    if not settings.coupon_valid:
        pytest.skip("OC_COUPON_VALID is not set: provide the code of a seeded valid coupon")
    add_to_cart(settings.product_id, 1)
    cart_page.open()
    expect(cart_page.row_for(settings.product_name)).to_have_count(
        1, timeout=settings.timeout_ms
    )
    cart_page.apply_coupon(settings.coupon_valid)
    expect(cart_page.coupon_row().first).to_be_visible(timeout=settings.timeout_ms)
    discounts = [
        value for label, value in cart_page.totals().items() if label.startswith("Coupon")
    ]
    assert discounts
    assert all(value < 0 for value in discounts)


@pytest.mark.req("REQ-07")
def test_expired_coupon_is_rejected_tc_f4_bva_07(add_to_cart, cart_page, settings):
    if not settings.coupon_expired:
        pytest.skip("OC_COUPON_EXPIRED is not set: provide the code of a seeded expired coupon")
    add_to_cart(settings.product_id, 1)
    cart_page.open()
    cart_page.apply_coupon(settings.coupon_expired)
    expect(cart_page.error_alert()).to_be_visible(timeout=settings.timeout_ms)
    assert cart_page.coupon_row().count() == 0


@pytest.mark.req("REQ-07")
def test_unknown_coupon_is_rejected_tc_f4_dt_03(add_to_cart, cart_page, settings):
    add_to_cart(settings.product_id, 1)
    cart_page.open()
    cart_page.apply_coupon("NOSUCHCODE")
    expect(cart_page.error_alert()).to_be_visible(timeout=settings.timeout_ms)
    assert cart_page.coupon_row().count() == 0
