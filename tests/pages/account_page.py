from tests.pages.base_page import BasePage


class AccountPage(BasePage):
    def open_register(self):
        self.open_route("account/register")

    def open_login(self):
        self.open_route("account/login")

    def fill_registration(self, details, firstname=None):
        self.page.locator("#input-firstname").fill(
            details["firstname"] if firstname is None else firstname
        )
        self.page.locator("#input-lastname").fill(details["lastname"])
        self.page.locator("#input-email").fill(details["email"])
        telephone = self.page.locator("#input-telephone")
        if telephone.count() and telephone.is_visible():
            telephone.fill(details["telephone"])
        self.page.locator("#input-password").fill(details["password"])
        for box in self.page.locator("input[name='agree']").all():
            if box.is_visible() and not box.is_checked():
                box.check()

    def submit_registration(self):
        self.page.locator("#form-register button[type='submit']").click()
        self.settle()

    def field_error(self, name):
        return self.page.locator(f"#error-{name}")

    def login(self, email, password):
        self.page.locator("#input-email").fill(email)
        self.page.locator("#input-password").fill(password)
        self.page.locator("#form-login button[type='submit']").click()
        self.settle()
