"""BVA: review text, author and rating (ep-bva.md section 4; REQ-14). HTTP, product 40 (iPhone)."""
import pytest

from tests.support.epbva import sql_value

PRODUCT = 40


def _reviews():
    return int(sql_value("SELECT COUNT(*) FROM oc_review"))


def _check(shop, author, text, rating, accepted, field):
    before = _reviews()
    response = shop.review(PRODUCT, author, text, rating)
    if accepted:
        assert "success" in response, f"expected accepted, got {response}"
        assert _reviews() == before + 1
    else:
        assert field in response.get("error", {}), f"expected {field!r} error, got {response}"
        assert _reviews() == before


TEXT = [pytest.param(n, ok, id=f"TC-CAT-BVA-{i:02d}") for i, (n, ok) in enumerate(
    [(24, False), (25, True), (26, True), (999, True), (1000, True), (1001, False)], start=1)]
AUTHOR = [pytest.param(n, ok, id=f"TC-CAT-BVA-{i:02d}") for i, (n, ok) in enumerate(
    [(2, False), (3, True), (4, True), (24, True), (25, True), (26, False)], start=7)]
RATING = [pytest.param(r, ok, id=f"TC-CAT-BVA-{i:02d}") for i, (r, ok) in enumerate(
    [(0, False), (1, True), (5, True), (6, False)], start=13)]


@pytest.mark.parametrize("length,accepted", TEXT)
def test_review_text_length(shop, length, accepted):
    _check(shop, "Tester", "x" * length, 5, accepted, "text")


@pytest.mark.parametrize("length,accepted", AUTHOR)
def test_review_author_length(shop, length, accepted):
    _check(shop, "a" * length, "x" * 30, 5, accepted, "author")


@pytest.mark.parametrize("rating,accepted", RATING)
def test_review_rating_value(shop, rating, accepted):
    """Rating sent directly in the request; the form only offers 1-5."""
    _check(shop, "Tester", "x" * 30, rating, accepted, "rating")
