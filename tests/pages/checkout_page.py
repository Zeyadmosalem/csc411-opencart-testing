import re

from tests.pages.base_page import BasePage


class CheckoutPage(BasePage):
    def open(self):
        self.open_route("checkout/checkout")

    def _address_field(self, name):
        return self.page.locator(
            f"#input-shipping-{name}:visible, #input-payment-{name}:visible"
        ).first

    def _accept_agreements(self):
        for box in self.page.locator("input[name='agree']").all():
            if box.is_visible() and not box.is_checked():
                box.check()

    def _choose_zone(self):
        zone = self._address_field("zone")
        zone.wait_for(state="visible")
        self.page.wait_for_function(
            "() => { const s = document.querySelector('#input-shipping-zone')"
            " || document.querySelector('#input-payment-zone');"
            " return s && s.options.length > 1; }"
        )
        zone.select_option(index=1)

    def fill_guest_details(self, details):
        guest = self.page.locator("#input-guest")
        if guest.count() and guest.is_visible():
            guest.check()
        self.page.locator("#input-firstname").fill(details["firstname"])
        self.page.locator("#input-lastname").fill(details["lastname"])
        self.page.locator("#input-email").fill(details["email"])
        telephone = self.page.locator("#input-telephone")
        if telephone.count() and telephone.is_visible():
            telephone.fill(details["telephone"])
        self._address_field("address-1").fill(details["address"])
        self._address_field("city").fill(details["city"])
        self._address_field("postcode").fill(details["postcode"])
        self._choose_zone()
        self._accept_agreements()

    def submit_details(self):
        # Wait for the register.save response: choosing a shipping method before
        # it finishes fails with "Shipping address required" (intermittent).
        with self.page.expect_response(lambda r: "checkout/register.save" in r.url):
            self.page.locator("#button-register").click()
        self.page.locator("#button-shipping-methods").wait_for(state="visible")
        self.settle()

    def choose_method(self, kind, preferred_prefix):
        self.page.locator(f"#button-{kind}-methods").click()
        options = self.page.locator(f"input[type='radio'][name='{kind}_method']")
        options.first.wait_for(state="visible")
        preferred = self.page.locator(
            f"input[type='radio'][name='{kind}_method'][value^='{preferred_prefix}']"
        )
        (preferred if preferred.count() else options).first.check()
        # The modal's confirm button can be clicked before its handler is bound
        # (intermittent): click again only if it is enabled and nothing was chosen.
        confirm = self.page.locator(f"#button-{kind}-method")
        for attempt in range(3):
            if confirm.is_enabled():
                confirm.click()
            try:
                self.page.wait_for_function(
                    "(id) => document.querySelector(id).value !== ''",
                    arg=f"#input-{kind}-method",
                    timeout=20000,
                )
                break
            except Exception:
                if attempt == 2:
                    raise
        self.page.locator(f"#modal-{kind}").wait_for(state="hidden")
        self.settle()

    def confirm_order(self):
        button = self.page.locator("#button-confirm")
        button.wait_for(state="visible")
        self._accept_agreements()
        button.click()
        self.page.wait_for_url(re.compile(r"checkout/success"))

    def place_guest_order(self, details):
        self.open()
        self.fill_guest_details(details)
        self.submit_details()
        self.choose_method("shipping", "flat")
        self.choose_method("payment", "cod")
        self.confirm_order()

    def success_heading(self):
        return self.page.locator("#content h1").first
