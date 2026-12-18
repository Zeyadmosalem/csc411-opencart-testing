import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system

REVIEW_TEXT_25 = "x" * 25
REVIEW_TEXT_24 = "x" * 24


@pytest.mark.req("REQ-14")
def test_review_at_lower_boundaries_is_accepted_tc_cat_bva_02_08(product_page, settings):
    product_page.open(settings.product_id)
    product_page.submit_review("Abc", REVIEW_TEXT_25, 1)
    expect(product_page.success_alert()).to_be_visible(timeout=settings.timeout_ms)


@pytest.mark.req("REQ-14")
def test_review_text_below_minimum_is_rejected_tc_cat_bva_01(product_page, settings):
    product_page.open(settings.product_id)
    product_page.submit_review("Abc", REVIEW_TEXT_24, 3)
    expect(product_page.page.locator("#error-text")).to_contain_text(
        "between 25 and 1000", timeout=settings.timeout_ms
    )
    assert product_page.page.locator(".alert-success").count() == 0
