import pytest

from tests.support.http_client import cart_quantities

pytestmark = pytest.mark.http_integration


@pytest.mark.req("REQ-03")
def test_catalog_product_is_added_to_cart_and_read_back(store_client, settings):
    product = store_client.get("product/product", product_id=settings.product_id)
    assert product.status_code == 200
    assert settings.product_name in product.text

    added = store_client.add_to_cart(settings.product_id, 2)
    assert added.status_code == 200
    body = added.json()
    assert "success" in body
    assert "error" not in body

    cart = store_client.cart_page()
    assert cart.status_code == 200
    assert settings.product_name in cart.text
    assert cart_quantities(cart.text) == [2]


@pytest.mark.req("REQ-07")
def test_cart_rejects_unknown_coupon_and_applies_no_discount(store_client, settings):
    store_client.add_to_cart(settings.product_id, 1)

    response = store_client.apply_coupon("NOSUCHCODE")
    assert response.status_code == 200
    body = response.json()
    assert "error" in body
    assert "success" not in body

    cart = store_client.cart_page()
    assert settings.product_name in cart.text
    assert "NOSUCHCODE" not in cart.text
