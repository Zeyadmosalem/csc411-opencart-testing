import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system


@pytest.mark.req("REQ-01")
def test_search_by_name_returns_matching_product_tc_f1_ep_01(search_page, settings):
    search_page.open(settings.search_term)
    expect(search_page.product_cards().first).to_be_visible(timeout=settings.timeout_ms)
    assert settings.product_name in search_page.product_names()


@pytest.mark.req("REQ-01")
def test_search_is_case_insensitive_tc_f1_ep_05(search_page, settings):
    search_page.open(settings.search_term.upper())
    expect(search_page.product_cards().first).to_be_visible(timeout=settings.timeout_ms)
    assert settings.product_name in search_page.product_names()


@pytest.mark.req("REQ-01")
def test_search_from_header_box_lists_product(page, search_page, settings):
    page.goto(settings.store_url("common/home"))
    search_page.search_from_header(settings.search_term)
    expect(search_page.product_cards().first).to_be_visible(timeout=settings.timeout_ms)
    assert settings.product_name in search_page.product_names()


@pytest.mark.req("REQ-01")
def test_search_requires_all_words_to_match(search_page, settings):
    search_page.open(f"{settings.search_term} zzzxqvw")
    expect(search_page.no_results_message()).to_be_visible(timeout=settings.timeout_ms)
    assert search_page.product_cards().count() == 0


@pytest.mark.req("REQ-02")
def test_search_without_match_shows_no_products_message_tc_f1_ep_06(search_page, settings):
    search_page.open("zzzxqvw")
    expect(search_page.no_results_message()).to_be_visible(timeout=settings.timeout_ms)
    assert search_page.product_cards().count() == 0


@pytest.mark.req("REQ-02")
def test_search_with_empty_keyword_returns_no_products_tc_f1_ep_09(search_page, settings):
    search_page.open()
    expect(search_page.page.locator("#content")).to_be_visible(timeout=settings.timeout_ms)
    assert search_page.product_cards().count() == 0
