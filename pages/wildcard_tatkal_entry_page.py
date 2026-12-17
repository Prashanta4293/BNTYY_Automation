from urllib.parse import urljoin

from playwright.sync_api import expect


class WildcardTatkalEntryPage:

    # Locators
    ENTRY_LINK = 'a[href$="/widlcard-and-tatkal"]'
    PAGE_HEADING = "main h1"
    ENTRY_FORM = "#myForm"
    DISTRICT_TABLE = "#attendance-list-table"
    TABLE_HEADER = "#attendance-list-table thead"
    SERIAL_NUMBER_HEADER = "#attendance-list-table th:nth-child(1)"
    DISTRICT_NAME_HEADER = "#attendance-list-table th:nth-child(2)"
    WILDCARD_ENTRY_HEADER = "#attendance-list-table th:nth-child(3)"
    TATKAL_ENTRY_HEADER = "#attendance-list-table th:nth-child(4)"
    TABLE_BODY = "#attendance-list-table tbody"
    DISTRICT_ROWS = "#attendance-list-table tbody tr"
    SERIAL_NUMBER_CELLS = "#attendance-list-table tbody td:nth-child(1)"
    DISTRICT_NAME_CELLS = "#attendance-list-table tbody td:nth-child(2)"
    WILDCARD_CHECKBOXES = '#attendance-list-table input[type="checkbox"][id^="wild_"]'
    TATKAL_CHECKBOXES = '#attendance-list-table input[type="checkbox"][id^="tatkal_"]'
    DISTRICT_ID_INPUTS = '#myForm input[type="hidden"][name^="distid_"]'
    TOTAL_COUNT_INPUT = '#myForm input[type="hidden"][name="total_count"]'
    CSRF_TOKEN_INPUT = '#myForm input[type="hidden"][name="_token"]'
    UPDATE_BUTTON = "#form_search"

    def __init__(self, page):
        self.page = page

    def find_district_row(self, district_name):
        row = self.page.locator(self.DISTRICT_ROWS).filter(
            has=self.page.get_by_role("cell", name=district_name, exact=True)
        )
        expect(row).to_have_count(1)
        return row

    def find_district_checkbox(self, district_name, checkbox_selector):
        row = self.find_district_row(district_name)
        relative_selector = checkbox_selector.removeprefix(f"{self.DISTRICT_TABLE} ")
        checkbox = row.locator(relative_selector)
        expect(checkbox).to_have_count(1)
        expect(checkbox).to_be_visible()
        return checkbox

    def get_checkbox_status(self, district_name, checkbox_selector):
        return self.find_district_checkbox(district_name, checkbox_selector).is_checked()

    def update_checkbox_status(self, district_name, checkbox_selector, enabled):
        checkbox = self.find_district_checkbox(district_name, checkbox_selector)
        action = self.page.locator(self.ENTRY_FORM).get_attribute("action")
        assert action, "The Wildcard & Tatkal Entry form has no update action."
        update_url = urljoin(self.page.url, action)

        checkbox.set_checked(enabled)
        expect(checkbox).to_be_checked(checked=enabled)

        with self.page.expect_event(
            "framenavigated", predicate=lambda frame: frame == self.page.main_frame
        ):
            with self.page.expect_response(
                lambda response: response.url == update_url
                and response.request.method == "POST"
            ) as update:
                self.page.locator(self.UPDATE_BUTTON).click()
            self._verify_update_response(update.value)

        expect(checkbox).to_be_checked(checked=enabled)

    def _verify_update_response(self, response):
        assert response.ok, f"Entry update returned HTTP {response.status}."
        result = response.json()
        assert not result.get("error"), f"Entry update failed: {result.get('message')}"

    def restore_checkbox_status(self, district_name, checkbox_selector, original):
        if self.get_checkbox_status(district_name, checkbox_selector) != original:
            self.update_checkbox_status(district_name, checkbox_selector, original)
