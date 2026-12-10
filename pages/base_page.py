
from playwright.sync_api import Page, expect


class BasePage:

    def __init__(self, page: Page):
        self.page = page

    def navigate(self, url: str):
        self.page.goto(url)

    def get_title(self):
        return self.page.title()

    def verify_url(self, expected_url: str):
        expect(self.page).to_have_url(expected_url)

    def take_screenshot(self, filename: str):
        self.page.screenshot(path=filename, full_page=True)
