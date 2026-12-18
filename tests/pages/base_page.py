class BasePage:
    def __init__(self, page, settings):
        self.page = page
        self.settings = settings

    def open_route(self, route, **params):
        self.page.goto(self.settings.store_url(route, **params))
        self.page.wait_for_load_state("domcontentloaded")

    def settle(self):
        self.page.wait_for_load_state("networkidle")

    def success_alert(self):
        return self.page.locator("#alert .alert-success, .alert-success").first

    def error_alert(self):
        return self.page.locator("#alert .alert-danger, .alert-danger").first
