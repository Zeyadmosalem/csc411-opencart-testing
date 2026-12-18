"""Helpers for the EP/BVA system tests (docs/test-design/ep-bva.md v1.1).

HTTP client that mimics the storefront forms (tokens, ajax header), a cart-page
parser and a small database helper for resets and the few SQL set-ups the test
design asks for (coupon minimum total, login-attempt timestamps).
"""
import html
import os
import re
import subprocess
import uuid
from pathlib import Path

import requests

REPO_ROOT = Path(__file__).resolve().parents[2]
_AJAX = {"X-Requested-With": "XMLHttpRequest"}


# ----------------------------------------------------------------- database
def reset_db():
    """Baseline database + seed data (scripts/reset-db.*), ~2 s."""
    if os.name == "nt":
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
               "-File", str(REPO_ROOT / "scripts" / "reset-db.ps1")]
    else:
        cmd = ["bash", str(REPO_ROOT / "scripts" / "reset-db.sh")]
    subprocess.run(cmd, cwd=REPO_ROOT, check=True, capture_output=True, text=True)


def sql(statement):
    """Run one SQL statement in the db container; returns the output lines."""
    result = subprocess.run(
        ["docker", "compose", "exec", "-T", "db", "mysql", "-uopencart", "-popencart",
         "opencart", "-N", "-B", "-e", statement],
        cwd=REPO_ROOT, check=True, capture_output=True, text=True,
    )
    return [line for line in result.stdout.splitlines() if line.strip()]


def sql_value(statement):
    rows = sql(statement)
    return rows[0] if rows else None


def unique_email(prefix="new.user"):
    return f"{prefix}.{uuid.uuid4().hex[:10]}@example.com"


# --------------------------------------------------------------- cart parser
_ROW = re.compile(r"<tr>(.*?)</tr>", re.S)
_AMOUNT = re.compile(r'<td class="text-end">\s*\$(-?[\d,]+\.\d+)\s*</td>')
_TOTAL_ROW = re.compile(
    r'<strong>([^<]+)</strong></td>\s*<td class="text-end">\s*\$(-?[\d,]+\.\d+)', re.S)


class CartLine:
    def __init__(self, chunk):
        name = re.search(r'text-wrap"><a [^>]*>([^<]+)</a>', chunk)
        self.name = html.unescape(name.group(1)).strip() if name else ""
        qty = re.search(r'name="quantity" value="(-?\d+)"', chunk)
        self.quantity = int(qty.group(1)) if qty else None
        key = re.search(r'name="key" value="(\d+)"', chunk)
        self.key = key.group(1) if key else None
        warn = re.search(r'invalid-feedback d-block">([^<]*)<', chunk)
        self.warning = html.unescape(warn.group(1)) if warn else ""
        self.out_of_stock = "***" in chunk
        amounts = [float(a.replace(",", "")) for a in _AMOUNT.findall(chunk)]
        self.unit_price = amounts[-2] if len(amounts) >= 2 else None
        self.line_total = amounts[-1] if amounts else None
        self.options = re.findall(r"<small>\s*([^<]*?)\s*</small>", chunk)


class Cart:
    def __init__(self, page_html):
        self.html = page_html
        body = re.search(r'<tbody>(.*?)</tbody>', page_html, re.S)
        self.lines = [CartLine(c) for c in _ROW.findall(body.group(1))] if body else []
        foot = re.search(r'<tfoot id="checkout-total">(.*?)</tfoot>', page_html, re.S)
        self.totals = {}
        if foot:
            for label, value in _TOTAL_ROW.findall(foot.group(1)):
                self.totals[html.unescape(label).strip()] = float(value.replace(",", ""))
        self.empty = "Your shopping cart is empty!" in page_html

    def line(self, product_name):
        for line in self.lines:
            if product_name in line.name:
                return line
        return None

    def coupon_discount(self):
        for label, value in self.totals.items():
            if label.startswith("Coupon"):
                return value
        return None


# ----------------------------------------------------------------- HTTP shop
class Shop:
    """One browser-like session (cookies) against the storefront."""

    def __init__(self, settings):
        self.settings = settings
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "csc411-epbva"

    def _get(self, route, **params):
        return self.session.get(self.settings.store_url(route, **params),
                                timeout=self.settings.http_timeout)

    def _form_action(self, route, form_marker):
        page = self._get(route).text
        match = re.search(rf'<form id="{form_marker}" action="([^"]+)"', page)
        assert match, f"form {form_marker} not found on {route}"
        return html.unescape(match.group(1))

    def _post_json(self, url, data):
        response = self.session.post(url, data=data, headers=_AJAX,
                                     timeout=self.settings.http_timeout)
        return response.json()

    def ajax(self, route, data):
        return self._post_json(self.settings.store_url(route), data)

    # ---- accounts
    def register(self, firstname="Test", lastname="User", email=None,
                 password="Test@12345", agree="1", **extra):
        data = {"firstname": firstname, "lastname": lastname,
                "email": email if email is not None else unique_email(),
                "password": password}
        if agree:
            data["agree"] = agree
        data.update(extra)
        return self._post_json(self._form_action("account/register", "form-register"), data)

    def login(self, email, password):
        return self._post_json(self._form_action("account/login", "form-login"),
                               {"email": email, "password": password})

    # ---- reviews
    def review(self, product_id, author, text, rating):
        page = self._get("product/product", product_id=product_id).text
        match = re.search(r"route=product/review\.write[^'\"]*", page)
        assert match, "review form not found"
        url = f"{self.settings.base_url}/index.php?" + html.unescape(match.group(0))
        return self._post_json(url, {"author": author, "text": text, "rating": rating})

    # ---- cart
    def add(self, product_id, quantity=1, option=None):
        data = {"product_id": product_id, "quantity": quantity}
        for key, value in (option or {}).items():
            data[f"option[{key}]"] = value
        return self.ajax("checkout/cart.add", data)

    def edit(self, key, quantity):
        return self.ajax("checkout/cart.edit", {"key": key, "quantity": quantity})

    def cart(self):
        return Cart(self._get("checkout/cart").text)

    def coupon(self, code):
        return self.ajax("extension/opencart/checkout/coupon.save", {"coupon": code})

    def checkout_blocked(self):
        """True when the checkout page bounces back to the cart (min qty / stock)."""
        response = self.session.get(self.settings.store_url("checkout/checkout"),
                                    allow_redirects=False, timeout=self.settings.http_timeout)
        return response.status_code in (301, 302) and "checkout/cart" in response.headers.get(
            "Location", "")

    def cart_item_count(self):
        """Number of lines in the cart."""
        return len(self.cart().lines)


def tc(case_id):
    """Parametrize a single-case test with its TC id, so `pytest -k TC-F4` finds it."""
    import pytest
    return pytest.mark.parametrize("tc_id", [pytest.param(case_id, id=case_id)])
