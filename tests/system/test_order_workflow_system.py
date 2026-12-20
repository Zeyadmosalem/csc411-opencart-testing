import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system


@pytest.fixture
def pending_order(add_to_cart, checkout_page, admin, guest_details, settings):
    add_to_cart(settings.product_id, 1)
    checkout_page.place_guest_order(guest_details)
    order_id = admin.latest_order_id()
    admin.open_order(order_id)
    return admin, order_id


@pytest.mark.req("REQ-13")
def test_order_moves_through_normal_flow_to_complete_tc_f6_st_21(pending_order, settings):
    admin, order_id = pending_order
    for status in ("Processing", "Shipped", "Complete"):
        before = admin.history_rows().count()
        admin.set_status(status)
        expect(admin.history_rows()).to_have_count(before + 1, timeout=settings.timeout_ms)
        assert status in admin.history_text()
    admin.open_order(order_id)
    assert admin.current_status() == "Complete"


@pytest.mark.req("REQ-13")
def test_pending_order_can_be_canceled_tc_f6_st_04(pending_order, settings):
    admin, _ = pending_order
    before = admin.history_rows().count()
    admin.set_status("Canceled")
    expect(admin.history_rows()).to_have_count(before + 1, timeout=settings.timeout_ms)
    assert "Canceled" in admin.history_text()


@pytest.mark.req("REQ-13")
def test_history_comment_is_stored_with_status_change(pending_order, settings):
    admin, _ = pending_order
    before = admin.history_rows().count()
    admin.set_status("Processing", "Packed by automated test")
    expect(admin.history_rows()).to_have_count(before + 1, timeout=settings.timeout_ms)
    assert "Packed by automated test" in admin.history_text()
