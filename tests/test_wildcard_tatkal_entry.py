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


def _angul_checkbox(entry, checkbox_selector):
    row = entry.page.locator(entry.DISTRICT_ROWS).filter(
        has=entry.page.get_by_role("cell", name="Angul", exact=True)
    )
    expect(row).to_have_count(1)
    relative_selector = checkbox_selector.removeprefix(f"{entry.DISTRICT_TABLE} ")
    checkbox = row.locator(relative_selector)
    expect(checkbox).to_have_count(1)
    expect(checkbox).to_be_visible()
    return checkbox


def _save_checkbox(entry, checkbox, enabled):
    page = entry.page
    form = page.locator(entry.ENTRY_FORM)
    action = form.get_attribute("action")
    assert action, "The Wildcard & Tatkal Entry form has no update action."
    checkbox.set_checked(enabled)
    expect(checkbox).to_be_checked(checked=enabled)

    with page.expect_event(
        "framenavigated", predicate=lambda frame: frame == page.main_frame
    ):
        with page.expect_response(
            lambda response: response.url == urljoin(page.url, action)
            and response.request.method == "POST"
        ) as update:
            page.locator(entry.UPDATE_BUTTON).click()
        response = update.value
        assert response.ok, f"Entry update returned HTTP {response.status}."
        result = response.json()
        assert not result.get("error"), f"Entry update failed: {result.get('message')}"

    expect(checkbox).to_be_checked(checked=enabled)


def _restore_checkbox(browser, checkbox_selector, original):
    page = browser.new_page()
    try:
        _sign_in(page)
        AdminNavigationPage(page).click_wildcard_tatkal_entry()
        entry = WildcardTatkalEntryPage(page)
        checkbox = _angul_checkbox(entry, checkbox_selector)
        if checkbox.is_checked() != original:
            _save_checkbox(entry, checkbox, original)
    finally:
        page.close()


def _verify_entry(page, browser, checkbox_selector, enabled, menu_selector, path, heading):
    _sign_in(page)
    navigation = AdminNavigationPage(page)
    navigation.click_wildcard_tatkal_entry()
    entry = WildcardTatkalEntryPage(page)
    checkbox = _angul_checkbox(entry, checkbox_selector)
    original = checkbox.is_checked()
    restore_needed = original != enabled

    try:
        _save_checkbox(entry, checkbox, enabled)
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
        if restore_needed:
            _restore_checkbox(browser, checkbox_selector, original)


@allure.id("BNTYY-WTE-027")
@allure.title("[BNTYY-WTE-027] Verify that the Add New Applicant menu and page should appear when the Wildcard checkbox is selected.")
def test_angul_wildcard_entry_enabled_opens_new_applicant_form(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.WILDCARD_CHECKBOXES, True,
        AdminNavigationPage.ADD_NEW_APPLICANT_LINK, "/add_new_applicant", "New Applicant Form",
    )


@allure.id("BNTYY-WTE-028")
@allure.title("[BNTYY-WTE-028] Verify that the Add New Applicant menu and page should disappear when the Wildcard checkbox is unselected.")
def test_angul_wildcard_entry_disabled_hides_new_applicant_menu(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.WILDCARD_CHECKBOXES, False,
        AdminNavigationPage.ADD_NEW_APPLICANT_LINK, "/add_new_applicant", "New Applicant Form",
    )


@allure.id("BNTYY-WTE-029")
@allure.title("[BNTYY-WTE-029] Verify that the Add Tatkal Application menu and page should appear when the Tatkal checkbox is selected.")
def test_angul_tatkal_entry_enabled_opens_tatkal_application_form(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.TATKAL_CHECKBOXES, True,
        AdminNavigationPage.ADD_TATKAL_APPLICATION_LINK, "/add_new_applicant?tatkal=1", "Tatkal Entry",
    )


@allure.id("BNTYY-WTE-030")
@allure.title("[BNTYY-WTE-030] Verify that the Add Tatkal Application menu and page should disappear when the Tatkal checkbox is unselected.")
def test_angul_tatkal_entry_disabled_hides_tatkal_application_menu(page, browser):
    _verify_entry(
        page, browser, WildcardTatkalEntryPage.TATKAL_CHECKBOXES, False,
        AdminNavigationPage.ADD_TATKAL_APPLICATION_LINK, "/add_new_applicant?tatkal=1", "Tatkal Entry",
    )
