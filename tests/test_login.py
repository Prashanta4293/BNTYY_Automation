
import pytest
import allure

from pages.login_page import LoginPage
from config.settings import (
    ADMIN_USERNAME,
    ADMIN_PASSWORD,
    ADMIN_CAPTCHA
)


@allure.feature("Admin Login")
@allure.story("Valid Admin Login")
@allure.id("BNTYY-LOGIN-001")
@allure.title("[BNTYY-LOGIN-001] Admin can sign in with valid credentials")
@pytest.mark.smoke
def test_valid_admin_login(page):

    login = LoginPage(page)

    # Open Admin Login page
    login.open()

    # Enter credentials
    login.enter_username(ADMIN_USERNAME)
    login.enter_password(ADMIN_PASSWORD)

    # Enter static CAPTCHA
    login.enter_captcha(ADMIN_CAPTCHA)

    # Submit login
    login.click_login()

    # Verify successful dashboard redirect
    page.wait_for_url("**/dashboard", timeout=20000)

    assert "/dashboard" in page.url

    print("\nAdmin login successful.")
    print("Dashboard URL:", page.url)
