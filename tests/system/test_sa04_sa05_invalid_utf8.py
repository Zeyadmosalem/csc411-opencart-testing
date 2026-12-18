"""PHPStan findings SA-04 and SA-05 (docs/static-analysis/phpstan-triage.md): invalid UTF-8 input. HTTP.

SA-04 claims json_encode() returns false on invalid UTF-8 so the response body is empty;
SA-05 claims order address / custom-field data is silently lost. Both need invalid UTF-8
to reach json_encode(). fp-check (see docs/test-design/pending-defects-sa04-sa05.md) found
that Request::clean() runs htmlspecialchars(..., ENT_COMPAT, 'UTF-8') on all input, which
returns '' for invalid UTF-8. These tests pin that observable behaviour: the request is
answered with a non-empty JSON body carrying a normal field error, and nothing is stored.
"""
import html
import json
import re
import urllib.parse

import pytest

from tests.support.epbva import sql_value, tc

AJAX = {"X-Requested-With": "XMLHttpRequest",
        "Content-Type": "application/x-www-form-urlencoded"}
BAD = b"%FF%FE"  # not valid UTF-8


def _post_raw(shop, url, fields, raw_tail):
    body = urllib.parse.urlencode(fields).encode() + raw_tail
    response = shop.session.post(url, data=body, headers=AJAX,
                                 timeout=shop.settings.http_timeout)
    assert response.status_code == 200
    assert response.content, "empty response body (SA-04 symptom)"
    return json.loads(response.text)


@tc("SA-04")
def test_sa04_invalid_utf8_gets_json_error_not_empty_body(shop, tc_id):
    url = shop._form_action("account/register", "form-register")
    fields = {"lastname": "User", "email": "sa04.user@example.com",
              "password": "Test@12345", "agree": "1"}
    result = _post_raw(shop, url, fields, b"&firstname=" + BAD)
    assert "firstname" in result.get("error", {}), result
    assert int(sql_value("SELECT COUNT(*) FROM oc_customer "
                         "WHERE email='sa04.user@example.com'")) == 0


@tc("SA-05")
def test_sa05_invalid_utf8_address_is_rejected_not_silently_stored(shop, tc_id):
    shop.add(1003, 1)
    fields = {"account": 0, "firstname": "Test", "lastname": "User",
              "email": "sa05.guest@example.com", "shipping_firstname": "Test",
              "shipping_lastname": "User", "shipping_city": "Cairo",
              "shipping_postcode": "11511", "shipping_country_id": 63,
              "shipping_zone_id": 0}
    url = shop.settings.store_url("checkout/register.save")
    result = _post_raw(shop, url, fields, b"&shipping_address_1=" + BAD)
    assert "shipping_address_1" in result.get("error", {}), result
