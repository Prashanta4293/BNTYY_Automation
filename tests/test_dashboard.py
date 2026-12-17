import csv
import json
from datetime import datetime
from pathlib import Path

import allure
import pytest

from pages.dashboard_page import DashboardPage


DATA_PATH = Path(__file__).resolve().parents[1] / "test_data" / "add_new_applicant.json"
with DATA_PATH.open(encoding="utf-8") as data_file:
    DASHBOARD_DATA = json.load(data_file)



@allure.feature("Admin Dashboard")
@allure.story("Important Dates Validation")
@allure.id("BNTYY_DB_05")
@allure.title("[BNTYY_DB_05] Verify Advertisement Date and Application Closing Date")
@pytest.mark.regression
def test_dashboard_important_dates(admin_page):
    admin_page.wait_for_url("**/dashboard", timeout=20000)
    dashboard = DashboardPage(admin_page)
    dashboard.verify_important_dates()
    print("\nBNTYY_DB_05 completed successfully.")


@allure.feature("Admin Dashboard")
@allure.story("District-wise Dashboard Count Validation")
@allure.id("BNTYY_DB_06")
@allure.title("[BNTYY_DB_06] Capture Dashboard Counts for All Districts")
@pytest.mark.regression
def test_dashboard_counts_for_all_districts(admin_page):
    admin_page.wait_for_url("**/dashboard", timeout=20000)
    dashboard = DashboardPage(admin_page)
    districts = dashboard.get_all_districts()
    print(f"\nTotal districts found: {len(districts)}")
    scheme, trip_group = DASHBOARD_DATA["scheme"], DASHBOARD_DATA["trip_group"]
    reference_counts = dashboard.get_district_report_counts(scheme, trip_group)
    assert {district["name"] for district in districts} == reference_counts.keys()

    reports_dir = Path(__file__).resolve().parents[1] / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = reports_dir / f"dashboard_counts_BNTYY_DB_06_{timestamp}.csv"
    fieldnames = [
        "District",
        "Total District Quota",
        "Applications Received",
        "Single Applications",
        "Couple Applications",
        "Applications Approved",
        "Applications Rejected",
    ]
    with csv_path.open(mode="x", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for index, district in enumerate(districts, start=1):
            district_name = district["name"]
            print(f"\nProcessing district {index}/{len(districts)}: {district_name}")
            expected_counts = reference_counts[district_name]
            dashboard.search_dashboard_by_district(
                district["value"], scheme, trip_group, expected_counts=expected_counts
            )
            counts = dashboard.capture_dashboard_counts()
            assert counts == expected_counts, f"Dashboard counts changed for {district_name}."
            writer.writerow({"District": district_name, **counts})
            csv_file.flush()

    assert csv_path.is_file(), "Dashboard count CSV was not created"
    allure.attach.file(str(csv_path), name="District-wise dashboard counts", extension="csv")
    print(f"\nBNTYY_DB_06 completed successfully. Total districts processed: {len(districts)}")
    print(f"Dashboard count report: {csv_path}")
