import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.system


@pytest.mark.req("REQ-09")
def test_register_new_customer_tc_f7_ep_01(account_page, guest_details, settings):
    account_page.open_register()
    account_page.fill_registration(guest_details)
    account_page.submit_registration()
    expect(account_page.page).to_have_url(
        re.compile(r"account/success"), timeout=settings.timeout_ms
    )


@pytest.mark.req("REQ-09")
def test_register_rejects_empty_first_name_tc_f7_bva_01(account_page, guest_details, settings):
    account_page.open_register()
    account_page.fill_registration(guest_details, firstname="")
    account_page.submit_registration()
    expect(account_page.field_error("firstname")).not_to_be_empty(
        timeout=settings.timeout_ms
    )
    assert "account/success" not in account_page.page.url


@pytest.mark.req("REQ-10")
def test_login_lockout_after_five_failed_attempts_tc_f7_bva_24(
    account_page, context, guest_details, settings
):
    account_page.open_register()
    account_page.fill_registration(guest_details)
    account_page.submit_registration()
    expect(account_page.page).to_have_url(
        re.compile(r"account/success"), timeout=settings.timeout_ms
    )
    context.clear_cookies()

    for _ in range(5):
        account_page.open_login()
        account_page.login(guest_details["email"], "WrongPass#1")
        expect(account_page.error_alert()).to_be_visible(timeout=settings.timeout_ms)

    account_page.open_login()
    account_page.login(guest_details["email"], guest_details["password"])
    expect(account_page.error_alert()).to_be_visible(timeout=settings.timeout_ms)
    account_page.open_route("account/account")
    expect(account_page.page).to_have_url(
        re.compile(r"account/login"), timeout=settings.timeout_ms
    )
