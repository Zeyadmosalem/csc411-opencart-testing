import re
from urllib.parse import parse_qs, urlparse

from tests.pages.base_page import BasePage


class AdminPage(BasePage):
    def __init__(self, page, settings):
        super().__init__(page, settings)
        self.token = None

    def login(self):
        self.page.goto(self.settings.admin_login_url())
        self.page.locator("#input-username").fill(self.settings.admin_user)
        self.page.locator("#input-password").fill(self.settings.admin_password)
        self.page.locator("button[type='submit']").click()
        self.page.wait_for_url(re.compile(r"user_token="))
        query = parse_qs(urlparse(self.page.url).query)
        self.token = query["user_token"][0]

    def open_orders(self):
        self.page.goto(self.settings.admin_url("sale/order", self.token))

    def latest_order_id(self):
        self.open_orders()
        box = self.page.locator("input[name='selected[]']").first
        box.wait_for(state="attached")
        return int(box.get_attribute("value"))

    def open_order(self, order_id):
        self.page.goto(
            self.settings.admin_url("sale/order.info", self.token, order_id=order_id)
        )
        self.history_rows().first.wait_for(state="attached")

    def current_status(self):
        select = self.page.locator("#input-order-status")
        select.wait_for(state="attached")
        return select.evaluate("e => e.options[e.selectedIndex].text").strip()

    def history_rows(self):
        return self.page.locator("#history tbody tr")

    def history_text(self):
        return self.page.locator("#history").inner_text()

    def set_status(self, status, comment=""):
        self.page.locator("#input-order-status").select_option(label=status)
        if comment:
            self.page.locator("#input-history").fill(comment)
        self.page.locator("#button-history").click()
        outcome = self.page.locator("#alert .alert-success, #alert .alert-danger").first
        outcome.wait_for(state="visible")
        if "alert-danger" in (outcome.get_attribute("class") or ""):
            raise AssertionError(outcome.inner_text())
