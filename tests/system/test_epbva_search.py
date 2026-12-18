"""EP: search keyword (ep-bva.md section 1; REQ-01, REQ-02). Playwright via SearchPage."""
import pytest

NO_MATCH = "There is no product that matches the search criteria."

# (keyword, descriptions ticked, must be listed, must not be listed, expect no-match message)
CASES = [
    pytest.param("iphone", False, ["iPhone"], [], False, id="TC-F1-EP-01"),
    pytest.param("macbook air", False, ["MacBook Air"], ["MacBook Pro"], False, id="TC-F1-EP-02"),
    pytest.param("screen", True, ["Samsung SyncMaster 941BW"], [], False, id="TC-F1-EP-03"),
    pytest.param("product 11", False, ["iPhone"], [], False, id="TC-F1-EP-04"),
    pytest.param("IPHONE", False, ["iPhone"], [], False, id="TC-F1-EP-05"),
    pytest.param("zzqx", False, [], [], True, id="TC-F1-EP-06"),
    pytest.param("macbook banana", False, [], [], True, id="TC-F1-EP-07"),
    pytest.param("screen", False, [], ["Samsung SyncMaster 941BW"], False, id="TC-F1-EP-08"),
]


def _open(search_page, keyword, descriptions):
    params = {"search": keyword}
    if descriptions:
        params["description"] = "1"
    search_page.open_route("product/search", **params)


@pytest.mark.parametrize("keyword,descriptions,listed,not_listed,no_match", CASES)
def test_search_keyword_partitions(search_page, keyword, descriptions, listed, not_listed, no_match):
    _open(search_page, keyword, descriptions)
    names = search_page.product_names()
    for name in listed:
        assert name in names, f"{name!r} should be listed for {keyword!r}, got {names}"
    for name in not_listed:
        assert name not in names, f"{name!r} must not be listed for {keyword!r}, got {names}"
    if no_match:
        assert names == []
        assert NO_MATCH in search_page.page.content()


@pytest.mark.parametrize("keyword", [pytest.param("   ", id="TC-F1-EP-09")])
def test_search_blank_keyword_performs_no_search(search_page, keyword):
    """Blank keyword: no product list and no error."""
    _open(search_page, keyword, False)
    assert search_page.product_names() == []
    assert search_page.error_alert().count() == 0
    assert "Fatal error" not in search_page.page.content()


@pytest.mark.parametrize("keyword", [pytest.param("' OR 1=1 --", id="TC-F1-EP-10")])
def test_search_sql_text_is_treated_as_text(search_page, keyword):
    """No products, no database error, the input is shown escaped in the search box."""
    _open(search_page, keyword, False)
    assert search_page.product_names() == []
    content = search_page.page.content()
    assert NO_MATCH in content
    assert "SQL" not in content and "mysqli" not in content.lower() and "Fatal error" not in content
    assert search_page.page.locator("#input-search").input_value() == keyword


# ---------------------------------------------------- category-limited search
# ep-bva.md section 1b (v1.2; REQ-02). Categories: 18 Laptops, 20 Desktops, 25 Components,
# 28 Monitors (child of 25). (keyword, category id, include subcategories, listed, not listed)
CATEGORY_CASES = [
    pytest.param("macbook", 18, False, ["MacBook", "MacBook Air", "MacBook Pro"], [], id="TC-F1-EP-11"),
    pytest.param("macbook", 20, False, ["MacBook", "MacBook Air"], ["MacBook Pro"], id="TC-F1-EP-12"),
    pytest.param("iphone", 18, False, [], ["iPhone"], id="TC-F1-EP-13"),
    pytest.param("csc411", 25, False, [], ["CSC411 Colour Option Shirt"], id="TC-F1-EP-14"),
    pytest.param("csc411", 25, True, ["CSC411 Colour Option Shirt"], [], id="TC-F1-EP-15"),
    pytest.param("csc411", 28, False, ["CSC411 Colour Option Shirt"],
                 ["CSC411 Plain Taxable Item", "CSC411 Limited Stock Widget"], id="TC-F1-EP-16"),
    pytest.param("csc411", 99999, False, [], ["CSC411 Colour Option Shirt"], id="TC-F1-EP-18"),
]


@pytest.mark.parametrize("keyword,category,subcategories,listed,not_listed", CATEGORY_CASES)
def test_search_limited_to_category(search_page, keyword, category, subcategories, listed, not_listed):
    params = {"search": keyword, "category_id": str(category)}
    if subcategories:
        params["sub_category"] = "1"
    search_page.open_route("product/search", **params)
    names = search_page.product_names()
    for name in listed:
        assert name in names, f"{name!r} should be listed, got {names}"
    for name in not_listed:
        assert name not in names, f"{name!r} must not be listed, got {names}"
    if not listed:
        assert names == []
        assert NO_MATCH in search_page.page.content()


@pytest.mark.parametrize("keyword", [pytest.param("", id="TC-F1-EP-17")])
def test_search_empty_keyword_with_category_performs_no_search(search_page, keyword):
    """REQ-02: an empty keyword performs no search, even with a category chosen."""
    search_page.open_route("product/search", search=keyword, category_id="20")
    assert search_page.product_names() == []
    assert search_page.error_alert().count() == 0
    assert "Fatal error" not in search_page.page.content()
