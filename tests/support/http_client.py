import re

import requests

_INPUT_TAG = re.compile(r"<input[^>]*>", re.IGNORECASE)
_QUANTITY_NAME = re.compile(r"""name=["']quantity["']""", re.IGNORECASE)
_VALUE_ATTR = re.compile(r"""value=["'](\d+)["']""", re.IGNORECASE)


def cart_quantities(html):
    values = []
    for tag in _INPUT_TAG.findall(html):
        if _QUANTITY_NAME.search(tag):
            match = _VALUE_ATTR.search(tag)
            if match:
                values.append(int(match.group(1)))
    return values


class StoreClient:
    def __init__(self, settings):
        self.settings = settings
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "csc411-http-integration"})

    def get(self, route, **params):
        return self.session.get(
            self.settings.store_url(route, **params),
            timeout=self.settings.http_timeout,
        )

    def post(self, route, data=None, **params):
        return self.session.post(
            self.settings.store_url(route, **params),
            data=data or {},
            timeout=self.settings.http_timeout,
            headers={"X-Requested-With": "XMLHttpRequest"},
        )

    def post_json(self, route, data=None):
        response = self.post(route, data)
        if self._is_json(response) or "." not in route:
            return response
        index = route.rfind(".")
        retry = self.post(route[:index] + "|" + route[index + 1:], data)
        return retry if self._is_json(retry) else response

    def add_to_cart(self, product_id, quantity=1):
        return self.post_json(
            "checkout/cart.add", {"product_id": product_id, "quantity": quantity}
        )

    def cart_page(self):
        return self.get("checkout/cart")

    def apply_coupon(self, code):
        return self.post_json("extension/opencart/checkout/coupon.save", {"coupon": code})

    @staticmethod
    def _is_json(response):
        try:
            response.json()
        except ValueError:
            return False
        return True
