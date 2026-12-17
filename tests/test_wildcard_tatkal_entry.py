from urllib.parse import urljoin

import allure
import pytest
from playwright.sync_api import expect

from config.settings import (
    ADMIN_CAPTCHA,
    ADMIN_PASSWORD,
    ADMIN_USERNAME,
    DISTRICT_CAPTCHA,
    DISTRICT_PASSWORD,
    DISTRICT_USERNAME,
)
from pages.admin_navigation_page import AdminNavigationPage
from pages.login_page import LoginPage
from pages.wildcard_tatkal_entry_page import WildcardTatkalEntryPage


pytestmark = pytest.mark.regression


@pytest.fixture(autouse=True)
def require_serial_execution(request):
    if hasattr(request.config, "workerinput"):
        pytest.fail("Run Wildcard & Tatkal Entry tests serially with pytest -n 0.")


def _sign_in(page, *, district=False):
    login = LoginPage(page)
    if district:
        role = "Angul District User"
        assert DISTRICT_USERNAME and DISTRICT_PASSWORD and DISTRICT_CAPTCHA, (
            f"Configure the credentials and CAPTCHA for {role} in settings."
        )
        login.login_as_district(DISTRICT_USERNAME, DISTRICT_PASSWORD, DISTRICT_CAPTCHA)
    else:
        role = "State User"
        assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
            f"Configure the credentials and CAPTCHA for {role} in settings."
        )
        login.login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    expect(
        page.get_by_role("heading", name=login.DASHBOARD_HEADING, exact=True)
    ).to_be_visible(timeout=20_000)
    expect(
        page.locator(AdminNavigationPage.PROFILE_MENU_TOGGLE)
    ).to_have_text(role)


def _verify_entry(page, browser, checkbox_selector, enabled, menu_selector, path, heading):
    _sign_in(page)
    navigation = AdminNavigationPage(page)
    navigation.click_wildcard_tatkal_entry()
    entry = WildcardTatkalEntryPage(page)
    district_name = "Angul"
    original = entry.get_checkbox_status(district_name, checkbox_selector)

    try:
        entry.update_checkbox_status(district_name, checkbox_selector, enabled)
        navigation.click_logout()
        expect(page.locator(navigation.PROFILE_MENU_TOGGLE)).to_be_hidden()
        _sign_in(page, district=True)
        expect(page.locator(navigation.SIDEBAR)).to_be_visible()
        menu = page.locator(menu_selector)

        if enabled:
            expect(menu).to_be_visible()
            expected_url = urljoin(page.url, path)
            menu.click()
            expect(page).to_have_url(expected_url)
            expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible()
        else:
            expect(menu).to_be_hidden()
    finally:
        if original != enabled:
            cleanup_page = browser.new_page()
            try:
                _sign_in(cleanup_page)
                AdminNavigationPage(cleanup_page).click_wildcard_tatkal_entry()
                WildcardTatkalEntryPage(cleanup_page).restore_checkbox_status(
                    district_name, checkbox_selector, original
                )
            finally:
                cleanup_page.close()


@allure.id("BNTYY-WTE-031")
@allure.title("[BNTYY-WTE-031] Verify that the Add New Applicant menu and page should appear when the Wildcard checkbox is selected.")
def test_angul_wildcard_entry_enabled_opens_new_applicant_form(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.WILDCARD_CHECKBOXES, True,
        AdminNavigationPage.ADD_NEW_APPLICANT_LINK, "/add_new_applicant", "New Applicant Form",
    )


@allure.id("BNTYY-WTE-032")
@allure.title("[BNTYY-WTE-032] Verify that the Add New Applicant menu and page should disappear when the Wildcard checkbox is unselected.")
def test_angul_wildcard_entry_disabled_hides_new_applicant_menu(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.WILDCARD_CHECKBOXES, False,
        AdminNavigationPage.ADD_NEW_APPLICANT_LINK, "/add_new_applicant", "New Applicant Form",
    )


@allure.id("BNTYY-WTE-033")
@allure.title("[BNTYY-WTE-033] Verify that the Add Tatkal Application menu and page should appear when the Tatkal checkbox is selected.")
def test_angul_tatkal_entry_enabled_opens_tatkal_application_form(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.TATKAL_CHECKBOXES, True,
        AdminNavigationPage.ADD_TATKAL_APPLICATION_LINK, "/add_new_applicant?tatkal=1", "Tatkal Entry",
    )


@allure.id("BNTYY-WTE-034")
@allure.title("[BNTYY-WTE-034] Verify that the Add Tatkal Application menu and page should disappear when the Tatkal checkbox is unselected.")
def test_angul_tatkal_entry_disabled_hides_tatkal_application_menu(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.TATKAL_CHECKBOXES, False,
        AdminNavigationPage.ADD_TATKAL_APPLICATION_LINK, "/add_new_applicant?tatkal=1", "Tatkal Entry",
    )
