from tests.pages.base_page import BasePage


class ProductPage(BasePage):
    def open(self, product_id):
        self.open_route("product/product", product_id=product_id)

    def title(self):
        return self.page.locator("#content h1").first

    def set_quantity(self, quantity):
        self.page.locator("#input-quantity").fill(str(quantity))

    def add_to_cart(self, quantity=None):
        if quantity is not None:
            self.set_quantity(quantity)
        self.page.locator("#button-cart").click()

    def option_errors(self):
        return self.page.locator("[id^='error-option-']")

    def submit_review(self, author, text, rating):
        tab = self.page.locator("a[href='#tab-review']")
        if tab.count():
            tab.first.click()
        self.page.locator("#input-author").fill(author)
        self.page.locator("#input-text").fill(text)
        self.page.locator(f"input[name='rating'][value='{rating}']").check()
        self.page.locator("#button-review").click()
        self.settle()
