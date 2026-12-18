"""BVA: cart quantity (ep-bva.md section 5; REQ-03, REQ-05, REQ-06; RR-04, SA-09). HTTP.

Product 1001 (10.00, minimum 3) for the minimum boundary, product 1000 (50.00, stock 5)
for the stock boundary. Quantity is changed through the cart edit request.
"""
import pytest

from tests.support.epbva import tc

MIN3 = ("CSC411 Minimum Three Pack", 1001)
WIDGET = ("CSC411 Limited Stock Widget", 1000)


def _cart_at(shop, product, quantity, first=None):
    name, pid = product
    assert "success" in shop.add(pid, first if first is not None else quantity)
    cart = shop.cart()
    line = cart.line(name)
    if first is not None:
        shop.edit(line.key, quantity)
        cart = shop.cart()
    return cart, cart.line(name)


@tc("TC-F3-BVA-01")
def test_negative_quantity_never_leaves_negative_totals(shop, tc_id):
    """TC-F3-BVA-01: invariant oracle (no negative quantity or total); the outcome is recorded."""
    cart, line = _cart_at(shop, MIN3, 3)
    shop.edit(line.key, -1)
    cart = shop.cart()
    after = cart.line(MIN3[0])
    if after is not None:  # input rejected, line unchanged
        assert after.quantity == 3 and after.line_total == 30.00
    else:  # treated as 0 and removed
        assert cart.empty
    assert all(v >= 0 for v in cart.totals.values()), cart.totals
    print(f"TC-F3-BVA-01 actual: line {'kept at ' + str(after.quantity) if after else 'removed'}")


@tc("TC-F3-BVA-02")
def test_zero_quantity_removes_line(shop, tc_id):
    """TC-F3-BVA-02"""
    cart, line = _cart_at(shop, MIN3, 3)
    shop.edit(line.key, 0)
    cart = shop.cart()
    assert cart.line(MIN3[0]) is None
    assert cart.empty and not cart.lines


@pytest.mark.parametrize("quantity,warned,total", [
    pytest.param(2, True, 20.00, id="TC-F3-BVA-03"),
    pytest.param(3, False, 30.00, id="TC-F3-BVA-04"),
    pytest.param(4, False, 40.00, id="TC-F3-BVA-05"),
])
def test_minimum_quantity_boundary(shop, quantity, warned, total):
    cart, line = _cart_at(shop, MIN3, quantity, first=3)
    assert line is not None and line.quantity == quantity
    assert line.line_total == total
    assert ("Minimum order amount" in line.warning) is warned, line.warning
    assert shop.checkout_blocked() is warned
    if quantity == 4:
        assert cart.totals["Sub-Total"] == 40.00


@pytest.mark.parametrize("quantity,flagged,total", [
    pytest.param(6, True, 300.00, id="TC-F3-BVA-06"),
    pytest.param(5, False, 250.00, id="TC-F3-BVA-07"),
])
def test_stock_boundary(shop, quantity, flagged, total):
    cart, line = _cart_at(shop, WIDGET, quantity, first=1)
    assert line.quantity == quantity and line.line_total == total
    assert line.out_of_stock is flagged
    assert shop.checkout_blocked() is flagged
