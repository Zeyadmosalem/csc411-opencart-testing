"""HTTP helper for the checkout steps of OpenCart 4.1.0.4 (REQ-08 totals, REQ-11 conditions, REQ-13 cancel).

It replays what the checkout page does in the browser, one request per step, on the session
of an `epbva.Shop`: guest details and addresses (register.save), shipping method (quote, save),
payment method (getMethods, save), terms (agree), confirm (confirm.confirm) and the cash-on-delivery
confirmation that places the order. Every method returns the raw answer, so a test can see
exactly which step refused and how.
"""
import html
import re

from tests.support.epbva import _TOTAL_ROW, sql, sql_value

EGYPT, CAIRO = 63, 1011  # country and zone of the seeded shoppers (docker/db/initdb/02-seed.sql)


def order_count():
    """All rows in oc_order (also the "missing" orders, status 0, that confirm creates)."""
    return int(sql_value("SELECT COUNT(*) FROM oc_order"))


def placed_order_count():
    """Orders that were really placed (status above 0)."""
    return int(sql_value("SELECT COUNT(*) FROM oc_order WHERE order_status_id > 0"))


def set_setting(key, value):
    """Set one store setting (oc_setting, store 0); returns the previous value or None."""
    previous = sql_value(f"SELECT value FROM oc_setting WHERE store_id=0 AND `key`='{key}'")
    sql(f"DELETE FROM oc_setting WHERE store_id=0 AND `key`='{key}'")
    sql("INSERT INTO oc_setting (store_id, code, `key`, value, serialized) "
        f"VALUES (0, 'config', '{key}', '{value}', 0)")
    return previous


def restore_setting(key, previous):
    sql(f"DELETE FROM oc_setting WHERE store_id=0 AND `key`='{key}'")
    if previous is not None:
        sql("INSERT INTO oc_setting (store_id, code, `key`, value, serialized) "
            f"VALUES (0, 'config', '{key}', '{previous}', 0)")


def parse_totals(page_html):
    """Total lines of the confirm step as {title: amount}."""
    foot = re.search(r"<tfoot>(.*?)</tfoot>", page_html, re.S)
    totals = {}
    if foot:
        for label, value in _TOTAL_ROW.findall(foot.group(1)):
            totals[html.unescape(label).strip()] = float(value.replace(",", ""))
    return totals


class Checkout:
    """The checkout steps on one shopper session."""

    def __init__(self, shop):
        self.shop = shop
        self.session = shop.session
        self.settings = shop.settings

    # ----------------------------------------------------------- raw requests
    def _post(self, route, data=None):
        response = self.session.post(
            self.settings.store_url(route), data=data or {},
            headers={"X-Requested-With": "XMLHttpRequest"},
            timeout=self.settings.http_timeout)
        try:
            return response.json()
        except ValueError:
            return {"non_json": response.text[:300], "status": response.status_code}

    def page(self):
        """GET checkout/checkout without following the redirect."""
        return self.session.get(self.settings.store_url("checkout/checkout"),
                                allow_redirects=False, timeout=self.settings.http_timeout)

    # ------------------------------------------------------------------ steps
    @staticmethod
    def details(**overrides):
        """Valid guest with a shipping address (payment address left out)."""
        data = {
            "account": "0", "customer_group_id": "1",
            "firstname": "Test", "lastname": "Customer",
            "email": "guest.checkout@example.com", "telephone": "0123456789",
            "payment_company": "", "payment_address_1": "", "payment_address_2": "",
            "payment_city": "", "payment_postcode": "",
            "payment_country_id": str(EGYPT), "payment_zone_id": str(CAIRO),
            "address_match": "0",
            "shipping_firstname": "Test", "shipping_lastname": "Customer",
            "shipping_company": "", "shipping_address_1": "12 Test Street",
            "shipping_address_2": "", "shipping_city": "Cairo",
            "shipping_postcode": "11511", "shipping_country_id": str(EGYPT),
            "shipping_zone_id": str(CAIRO),
            "password": "", "agree": "0", "newsletter": "0",
        }
        data.update({k: str(v) for k, v in overrides.items()})
        return data

    def register(self, **overrides):
        return self._post("checkout/register.save", self.details(**overrides))

    def use_saved_address(self, address_id):
        """Logged-in shopper: choose a saved address as the shipping address."""
        response = self.session.get(
            self.settings.store_url("checkout/shipping_address.address", address_id=address_id),
            headers={"X-Requested-With": "XMLHttpRequest"}, timeout=self.settings.http_timeout)
        return response.json()

    def shipping_quote(self):
        return self._post("checkout/shipping_method.quote")

    def shipping_save(self, code="flat.flat"):
        data = {} if code is None else {"shipping_method": code}
        return self._post("checkout/shipping_method.save", data)

    def payment_methods(self):
        return self._post("checkout/payment_method.getMethods")

    def payment_save(self, code="cod.cod"):
        data = {} if code is None else {"payment_method": code}
        return self._post("checkout/payment_method.save", data)

    def agree(self, ticked=True):
        return self._post("checkout/payment_method.agree", {"agree": "1"} if ticked else {})

    def confirm_html(self):
        return self.session.get(self.settings.store_url("checkout/confirm.confirm"),
                                timeout=self.settings.http_timeout).text

    def cod_confirm(self):
        return self._post("extension/opencart/payment/cod.confirm")

    # --------------------------------------------------------------- helpers
    @staticmethod
    def confirm_enabled(confirm_html):
        """The Confirm button is only rendered (enabled) when every condition is met."""
        return 'id="button-confirm"' in confirm_html

    def all_steps_valid(self, terms=False):
        """Run the valid path up to the confirm step; returns the answers of each step."""
        steps = {"register": self.register()}
        steps["shipping_quote"] = self.shipping_quote()
        steps["shipping_save"] = self.shipping_save()
        steps["payment_methods"] = self.payment_methods()
        steps["payment_save"] = self.payment_save()
        if terms:
            steps["agree"] = self.agree()
        steps["confirm_html"] = self.confirm_html()
        return steps


def place_guest_order(shop, product_id, quantity=1, coupon=None):
    """Guest order by cash on delivery (status Pending); returns the order id."""
    assert "success" in shop.add(product_id, quantity)
    if coupon:
        assert "success" in shop.coupon(coupon)
    co = Checkout(shop)
    steps = co.all_steps_valid()
    assert co.confirm_enabled(steps["confirm_html"]), steps
    answer = co.cod_confirm()
    assert "checkout/success" in answer.get("redirect", ""), answer
    shop.session.get(answer["redirect"])  # the success page empties the cart
    return int(sql_value("SELECT MAX(order_id) FROM oc_order"))
