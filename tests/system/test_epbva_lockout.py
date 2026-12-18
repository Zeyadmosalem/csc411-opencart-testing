"""EP/BVA: login lockout (ep-bva.md section 9; REQ-10, F7). HTTP.

Customer 1002 lockout.customer@example.com is reserved for these cases; the
login-attempt table is cleared before each case. Time shifts edit
oc_customer_login.date_modified (the last-failure timestamp).
"""
import pytest

from tests.support.epbva import Shop, sql

LOCKED = "lockout.customer@example.com"
OTHER = "test.customer@example.com"
GOOD = "Test@1234"


@pytest.fixture(autouse=True)
def clean_attempts():
    sql("DELETE FROM oc_customer_login")
    yield


def _fail(shop, times, email=LOCKED):
    for _ in range(times):
        response = shop.login(email, "wrong-password")
        assert "error" in response, response


def _shift_last_failure(minutes, email=LOCKED):
    sql(f"UPDATE oc_customer_login SET date_modified = NOW() - INTERVAL {minutes} MINUTE "
        f"WHERE email='{email}'")


def _logged_in(shop, response):
    return "redirect" in response and "account/account" in response["redirect"]


def _assert_refused(shop, response):
    assert "error" in response and response["error"].get("warning"), response
    assert not _logged_in(shop, response)


@pytest.mark.parametrize("failures,allowed", [
    pytest.param(4, True, id="TC-F7-BVA-23"),
    pytest.param(5, False, id="TC-F7-BVA-24"),
    pytest.param(6, False, id="TC-F7-BVA-25"),
])
def test_failed_attempt_count_boundary(shop, failures, allowed):
    _fail(shop, failures)
    response = shop.login(LOCKED, GOOD)
    if allowed:
        assert _logged_in(shop, response), response
    else:
        _assert_refused(shop, response)


@pytest.mark.parametrize("minutes,allowed", [
    pytest.param(59, False, id="TC-F7-BVA-26"),
    pytest.param(60, True, id="TC-F7-BVA-27"),
    pytest.param(61, True, id="TC-F7-BVA-28"),
])
def test_lock_duration_boundary(shop, minutes, allowed):
    """-27: the instant itself is not defined by REQ-10; oracle = code reading (RR-10): allowed."""
    _fail(shop, 5)
    _shift_last_failure(minutes)
    response = shop.login(LOCKED, GOOD)
    if allowed:
        assert _logged_in(shop, response), response
    else:
        _assert_refused(shop, response)


@pytest.mark.parametrize("case", [pytest.param("counter-cleared", id="TC-F7-EP-07")])
def test_success_clears_counter(shop, case):
    _fail(shop, 4)
    assert _logged_in(shop, shop.login(LOCKED, GOOD))
    fresh = Shop(shop.settings)  # new session after the successful login
    _fail(fresh, 4)
    assert _logged_in(fresh, fresh.login(LOCKED, GOOD))


@pytest.mark.parametrize("case", [pytest.param("per-email", id="TC-F7-EP-08")])
def test_lock_is_per_email(shop, case):
    _fail(shop, 5)
    _assert_refused(shop, shop.login(LOCKED, GOOD))
    other = Shop(shop.settings)
    assert _logged_in(other, other.login(OTHER, GOOD))
