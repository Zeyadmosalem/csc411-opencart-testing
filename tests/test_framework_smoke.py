import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.smoke


def test_storefront_home_page_loads_with_search_box(page, settings):
    page.goto(settings.store_url("common/home"))
    expect(page.locator("form[action*='search.redirect'] input[name='search']")).to_be_visible(
        timeout=settings.timeout_ms
    )


def test_admin_can_log_in_and_open_order_list(admin):
    admin.open_orders()
    assert "sale/order" in admin.page.url
