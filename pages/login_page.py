
from playwright.sync_api import expect
from config.settings import ADMIN_LOGIN_URL


class LoginPage:

    # Locators
    USERNAME = "#username"
    PASSWORD = "#password"
    CAPTCHA_INPUT = "#captcha"
    CAPTCHA_IMAGE = ".captcha img"
    CAPTCHA_REFRESH = ".btn-refresh"
    PASSWORD_VISIBILITY = ".toggle-password-visibility-btn"
    LOGIN_BUTTON = "#app_login_btn"
    RESPONSE_MESSAGE = "#responseMessage"
    DASHBOARD_HEADING = "User Dashboard"

    

    def __init__(self, page):
        self.page = page

    
    def login(self, username, password, captcha):
        self.open()
        self.enter_username(username)
        self.enter_password(password)
        self.enter_captcha(captcha)
        self.click_login()

        expect(
                self.page.get_by_role(
                    "heading",
                    name=self.DASHBOARD_HEADING
                )
        ).to_be_visible(timeout=20000)

    def login_as_admin(self, username, password, captcha):
        self.login(username, password, captcha)

    def login_as_district(self, username, password, captcha):
        self.login(username, password, captcha)    

    def open(self):
        self.page.goto(ADMIN_LOGIN_URL, wait_until="domcontentloaded")
        expect(self.page.locator(self.USERNAME)).to_be_visible()

    def enter_username(self, username):
        self.page.locator(self.USERNAME).fill(username)

    def enter_password(self, password):
        self.page.locator(self.PASSWORD).fill(password)

    def enter_captcha(self, captcha):
        self.page.locator(self.CAPTCHA_INPUT).fill(captcha)

    def refresh_captcha(self):
        self.page.locator(self.CAPTCHA_REFRESH).click()
        expect(self.page.locator(self.CAPTCHA_IMAGE)).to_be_visible()

    def click_login(self):
        self.page.locator(self.LOGIN_BUTTON).click()

    def get_response_message(self):
        return self.page.locator(self.RESPONSE_MESSAGE).inner_text().strip()

    def is_response_visible(self):
        return self.page.locator(self.RESPONSE_MESSAGE).locator(".alert").is_visible()

    def get_password_type(self):
        return self.page.locator(self.PASSWORD).get_attribute("type")

    def toggle_password_visibility(self):
        self.page.locator(self.PASSWORD_VISIBILITY).click()
