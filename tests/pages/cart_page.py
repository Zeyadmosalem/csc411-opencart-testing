import re

from tests.pages.base_page import BasePage
from tests.support.money import parse_money


class CartPage(BasePage):
    def open(self):
        self.open_route("checkout/cart")

    def rows(self):
        return self.page.locator("#shopping-cart tbody tr")

    def row_for(self, name):
        return self.rows().filter(has_text=name)

    def quantity_input(self, name):
        return self.row_for(name).locator("input[name='quantity']")

    def set_quantity(self, name, quantity):
        self.quantity_input(name).fill(str(quantity))
        self.row_for(name).locator("button[formaction*='edit']").click()
        self.settle()

    def remove(self, name):
        self.row_for(name).locator("a[href*='cart.remove']").click()
        self.settle()

    def unit_price(self, name):
        return parse_money(self.row_for(name).locator("td").all_inner_texts()[-2])

    def line_total(self, name):
        return parse_money(self.row_for(name).locator("td").all_inner_texts()[-1])

    def totals(self):
        result = {}
        for row in self.page.locator("#checkout-total tr, #shopping-cart tfoot tr").all():
            cells = row.locator("td").all_inner_texts()
            if len(cells) < 2:
                continue
            try:
                result[cells[0].strip().rstrip(":")] = parse_money(cells[-1])
            except ValueError:
                continue
        return result

    def empty_message(self):
        return self.page.locator("#shopping-cart").get_by_text("Your shopping cart is empty!")

    def minimum_warning(self):
        return self.page.locator("#shopping-cart").get_by_text(
            re.compile("minimum order amount", re.IGNORECASE)
        )

    def coupon_row(self):
        return self.page.locator("#checkout-total tr, #shopping-cart tfoot tr").filter(
            has_text="Coupon"
        )

    def open_coupon_panel(self):
        field = self.page.locator("#input-coupon")
        if not field.is_visible():
            self.page.locator("[data-bs-target='#collapse-coupon']").click()
            field.wait_for(state="visible")

    def apply_coupon(self, code):
        self.open_coupon_panel()
        self.page.locator("#input-coupon").fill(code)
        self.page.locator("button[formaction*='coupon.save']").click()
        self.settle()
