import re
import subprocess
import uuid
from pathlib import Path

import pytest
import requests
from playwright.sync_api import sync_playwright

from tests.pages import (
    AccountPage,
    AdminPage,
    CartPage,
    CheckoutPage,
    ProductPage,
    SearchPage,
)
from tests.support.config import load_settings
from tests.support.http_client import StoreClient


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)


@pytest.fixture(scope="session")
def settings():
    return load_settings()


@pytest.fixture(scope="session", autouse=True)
def environment_ready(settings):
    if settings.reset_command:
        subprocess.run(settings.reset_command, shell=True, check=True)
    url = settings.store_url("common/home")
    try:
        response = requests.get(url, timeout=settings.http_timeout)
        response.raise_for_status()
    except requests.RequestException as error:
        pytest.exit(f"OpenCart is not reachable at {url}: {error}", returncode=2)


@pytest.fixture(scope="session")
def browser(settings):
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(
            headless=settings.headless, slow_mo=settings.slow_mo
        )
        yield instance
        instance.close()


def _new_context(browser, settings):
    created = browser.new_context(
        viewport={"width": 1366, "height": 900}, locale="en-GB"
    )
    created.set_default_timeout(settings.timeout_ms)
    return created


@pytest.fixture
def context(browser, settings):
    created = _new_context(browser, settings)
    yield created
    created.close()


@pytest.fixture
def page(context, settings, request):
    current = context.new_page()
    yield current
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        target = Path(settings.artifacts_dir)
        target.mkdir(parents=True, exist_ok=True)
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", request.node.name)[:120]
        current.screenshot(path=str(target / f"{name}.png"), full_page=True)


@pytest.fixture
def search_page(page, settings):
    return SearchPage(page, settings)


@pytest.fixture
def product_page(page, settings):
    return ProductPage(page, settings)


@pytest.fixture
def cart_page(page, settings):
    return CartPage(page, settings)


@pytest.fixture
def checkout_page(page, settings):
    return CheckoutPage(page, settings)


@pytest.fixture
def account_page(page, settings):
    return AccountPage(page, settings)


@pytest.fixture
def admin(browser, settings):
    admin_context = _new_context(browser, settings)
    admin_page = AdminPage(admin_context.new_page(), settings)
    admin_page.login()
    yield admin_page
    admin_context.close()


@pytest.fixture
def store_client(settings):
    return StoreClient(settings)


@pytest.fixture
def guest_details():
    token = uuid.uuid4().hex[:10]
    return {
        "firstname": "Test",
        "lastname": "Customer",
        "email": f"guest.{token}@example.com",
        "telephone": "0123456789",
        "address": "12 Test Street",
        "city": "Cairo",
        "postcode": "11511",
        "password": "Test@12345",
    }


@pytest.fixture
def add_to_cart(product_page):
    def _add(product_id, quantity=1):
        product_page.open(product_id)
        product_page.add_to_cart(quantity)
        product_page.success_alert().wait_for(state="visible")

    return _add
