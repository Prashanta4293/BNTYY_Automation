import re
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Page, expect

from pages.admin_navigation_page import AdminNavigationPage
from pages.base_page import BasePage


class DashboardPage(BasePage):

    PAGE_HEADING = "main h1"
    SEARCH_ENDPOINT = "/admin/dashboard_summary"
    DISTRICT_REPORT_ENDPOINT = "/admin/dailyDistrictwiseReport"
    DISTRICT_REPORT_SCHEME = "#ap_scheme_id"
    DISTRICT_REPORT_TRIP_GROUP = "#ap_trip_group_id"
    DISTRICT_REPORT_DISTRICT = "#dist_id_1"
    DISTRICT_REPORT_SEARCH = "#ap_search_button"
    DISTRICT_REPORT_ROWS = "#application_list_table_body tr"
    SUMMARY_CARDS = {
        "Total District Quota": ("#dist_quota", "total_quotas"),
        "Applications Received": ("#Application_Received", "total_applications"),
        "Single Applications": ("#Single_Application", "total_single_applications"),
        "Couple Applications": ("#Couple_Application", "total_couple_applications"),
        "Applications Approved": ("#Application_Approved", "total_approved"),
        "Applications Rejected": ("#Application_Rejected", "total_rejected"),
    }

    def __init__(self, page: Page):
        super().__init__(page)
        self.advertisement_date = (
            page.get_by_text("Advertisement Date", exact=True)
            .locator("xpath=../..")
            .locator("div.fw-bold")
        )
        self.application_closing_date = (
            page.get_by_text("Application Closing Date", exact=True)
            .locator("xpath=../..")
            .locator("div.fw-bold")
        )
        self.district_dropdown = page.locator("#dist_id")
        self.scheme_dropdown = page.locator("#shceme_id")
        self.trip_group_dropdown = page.locator("#t_group")
        self.search_button = page.locator("#form_next")
        self.dashboard_cards = {
            name: page.locator(selector)
            for name, (selector, _) in self.SUMMARY_CARDS.items()
        }

    def open(self):
        if urlsplit(self.page.url).path.rstrip("/") != "/dashboard":
            AdminNavigationPage(self.page).click_dashboard()
        self.page.wait_for_load_state("load")
        heading = self.page.locator(self.PAGE_HEADING)
        expect(heading).to_be_visible()
        expect(heading).to_have_text("User Dashboard")

    def verify_important_dates(self):
        for name, locator in (
            ("Advertisement Date", self.advertisement_date),
            ("Application Closing Date", self.application_closing_date),
        ):
            expect(locator).to_be_visible()
            expect(locator).to_have_text(re.compile(r"\S"))
            print(f"{name}: {locator.inner_text().strip()}")

    def get_all_districts(self):
        districts = self.district_dropdown.locator("option").evaluate_all(
            """options => options
                .filter(option => option.value !== "" && !option.matches(":disabled"))
                .map(option => ({value: option.value, name: option.textContent.trim()}))
            """
        )
        assert districts, "No districts found in district dropdown"
        return districts

    def search_dashboard_by_district(
        self, district_value, scheme="BNTYY 2026-27", trip_group="2026-27", *, expected_counts=None
    ):
        self.district_dropdown.select_option(value=district_value)
        self.scheme_dropdown.select_option(label=scheme)
        self.trip_group_dropdown.select_option(label=trip_group)

        for name, dropdown in (
            ("District", self.district_dropdown),
            ("Scheme", self.scheme_dropdown),
            ("Trip Group", self.trip_group_dropdown),
        ):
            print(f"{name}: {dropdown.locator('option:checked').inner_text().strip()}")

        def is_summary_response(response):
            url = urlsplit(response.url)
            return (
                url.path == self.SEARCH_ENDPOINT
                and response.request.method == "GET"
                and {"district", "scheme", "trip_group"} <= parse_qs(url.query).keys()
            )

        with self.page.expect_response(is_summary_response) as search:
            self.search_button.click()
        response = search.value
        assert response.ok, f"Dashboard Search returned HTTP {response.status}."
        if expected_counts is None:
            summary = response.json()
            expected_counts = {
                name: str(summary[key]) for name, (_, key) in self.SUMMARY_CARDS.items()
            }
        for name, count in expected_counts.items():
            expect(self.dashboard_cards[name]).to_have_text(count, timeout=10000)

    def get_district_report_counts(self, scheme, trip_group):
        self.page.locator(self.DISTRICT_REPORT_SCHEME).select_option(label=scheme)
        self.page.locator(self.DISTRICT_REPORT_TRIP_GROUP).select_option(label=trip_group)
        self.page.locator(self.DISTRICT_REPORT_DISTRICT).select_option(value="")
        with self.page.expect_response(
            lambda response: urlsplit(response.url).path == self.DISTRICT_REPORT_ENDPOINT
            and response.request.method == "POST"
        ) as report:
            self.page.locator(self.DISTRICT_REPORT_SEARCH).click()
        response = report.value
        assert response.ok, f"District report returned HTTP {response.status}."

        rows = self.page.locator(self.DISTRICT_REPORT_ROWS)
        expect(rows.get_by_role("cell", name="Total", exact=True)).to_be_visible()
        values = rows.evaluate_all(
            """rows => rows.map(row => Array.from(row.cells, cell => cell.innerText.trim()))"""
        )
        counts = {}
        for serial, district, *metrics in values:
            if district == "Total":
                continue
            assert serial.isdecimal() and district not in counts, (
                f"Unexpected district report row for {district!r}."
            )
            counts[district] = dict(zip(self.SUMMARY_CARDS, metrics, strict=True))
        return counts

    def capture_dashboard_counts(self):
        counts = {}
        for name, locator in self.dashboard_cards.items():
            expect(locator).to_be_visible(timeout=10000)
            expect(locator).to_have_text(re.compile(r"\S"))
            counts[name] = locator.inner_text().strip()
            print(f"{name}: {counts[name]}")
        return counts
