import re

from tests.pages.base_page import BasePage


class SearchPage(BasePage):
    def open(self, keyword=""):
        self.open_route("product/search", search=keyword)

    def search_from_header(self, keyword):
        self.page.locator("form[action*='search.redirect'] input[name='search']").fill(keyword)
        self.page.locator("form[action*='search.redirect'] button").click()
        self.settle()

    def product_cards(self):
        return self.page.locator(".product-thumb, .product-layout")

    def product_names(self):
        return [
            name.strip()
            for name in self.page.locator(".product-thumb h4 a").all_inner_texts()
        ]

    def no_results_message(self):
        return self.page.get_by_text(re.compile("no product that matches", re.IGNORECASE))
