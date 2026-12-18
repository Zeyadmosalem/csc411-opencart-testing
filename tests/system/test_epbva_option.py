"""EP: required option on add to cart (ep-bva.md section 8; REQ-04, F2). Product 1002.

UI cases use Playwright (ProductPage / CartPage); cases the form cannot send use HTTP.
"""
import re

import pytest

from tests.support.epbva import tc

PRODUCT = 1002
NAME = "CSC411 Colour Option Shirt"


def _option_values(shop):
    """{'Red': value id, 'Blue': value id} read from the product page."""
    page = shop._get("product/product", product_id=PRODUCT).text
    select = re.search(r'<select name="option\[(\d+)\]".*?</select>', page, re.S)
    option_id = select.group(1)
    values = {label.strip(): vid for vid, label in
              re.findall(r'<option value="(\d+)">([^<(]+)', select.group(0))}
    return option_id, values


@pytest.fixture
def option(shop):
    return _option_values(shop)


@tc("TC-F2-EP-01")
def test_option_left_empty_is_rejected_in_ui(product_page, tc_id, cart_page):
    """TC-F2-EP-01"""
    product_page.open(PRODUCT)
    product_page.add_to_cart()
    product_page.page.locator("[id^='error-option-']").first.wait_for(state="visible")
    error = product_page.option_errors().first.inner_text()
    assert "required" in error.lower()
    assert "Select" in product_page.page.content()
    cart_page.open()
    assert cart_page.empty_message().count() >= 1


@tc("TC-F2-EP-02")
def test_option_missing_from_request_is_rejected(shop, tc_id):
    """TC-F2-EP-02"""
    response = shop.add(PRODUCT, 1)
    assert any(key.startswith("option_") for key in response.get("error", {})), response
    assert shop.cart().empty


@pytest.mark.parametrize("colour", [
    pytest.param("Red", id="TC-F2-EP-03"),
    pytest.param("Blue", id="TC-F2-EP-04"),
])
def test_option_valid_value_adds_line(product_page, cart_page, option, colour):
    option_id, values = option
    product_page.open(PRODUCT)
    product_page.page.locator(f"#input-option-{option_id}").select_option(label=colour)
    product_page.add_to_cart()
    product_page.success_alert().wait_for(state="visible")
    cart_page.open()
    assert cart_page.rows().count() == 1
    row = cart_page.row_for(NAME)
    assert colour in row.inner_text()
    assert cart_page.line_total(NAME) == 25.00


@pytest.mark.xfail(strict=True, reason=(
    "FINDING F2-EP-05 (not yet in the defect register): add-to-cart accepts an option value id "
    "that does not belong to the product; the line is added without the option and checkout "
    "is not blocked. Expected from REQ-04: not added. Reproduced 18 Dec 2026"))
@pytest.mark.parametrize("case", [pytest.param("unknown-value-id", id="TC-F2-EP-05")])
def test_option_unknown_value_id_is_not_added(shop, option, case):
    """TC-F2-EP-05 (exploratory): expected from the requirement is 'not added'."""
    option_id, values = option
    bogus = max(int(v) for v in values.values()) + 5000
    response = shop.add(PRODUCT, 1, option={option_id: bogus})
    cart = shop.cart()
    print(f"TC-F2-EP-05 actual: response={response} cart_lines={len(cart.lines)}")
    assert cart.empty, f"item with an option value that does not belong to the product was added: {response}"


TEXT_PRODUCT = 1008


def _text_option_id(shop):
    """product_option_id of the text option on product 1008, read from the product page."""
    page = shop._get("product/product", product_id=TEXT_PRODUCT).text
    return re.search(r'name="option\[(\d+)\]"', page).group(1)


@pytest.mark.parametrize("value, accepted", [
    pytest.param("ABC-1234", True, id="TC-F2-EP-06-match"),
    pytest.param("n/a", False, id="TC-F2-EP-06-nomatch"),
])
def test_text_option_pattern(shop, value, accepted):
    """TC-F2-EP-06: text option pattern /^[A-Z]{3}-[0-9]{4}$/ on product 1008 (seed).

    Matching value: added. Non-matching: not added, error keyed to that option.
    """
    option_id = _text_option_id(shop)
    response = shop.add(TEXT_PRODUCT, 1, option={option_id: value})
    if accepted:
        assert "success" in response, response
        assert len(shop.cart().lines) == 1
    else:
        assert f"option_{option_id}" in response.get("error", {}), response
        assert shop.cart().empty
