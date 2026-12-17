import json
import subprocess
import pytest
import allure

from pathlib import Path
from playwright.sync_api import Page
from pages.login_page import LoginPage

from config.settings import (
    ADMIN_USERNAME,
    ADMIN_PASSWORD,
    ADMIN_CAPTCHA
)


# Common Admin Login Fixture
@pytest.fixture
def admin_page(page: Page):

    login = LoginPage(page)

    login.login_as_admin(
        ADMIN_USERNAME,
        ADMIN_PASSWORD,
        ADMIN_CAPTCHA
    )

    yield page


# Screenshot on Test Pass or Failure
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not (report.passed or report.failed):
        return

    page = item.funcargs.get("page")
    if page is None or page.is_closed():
        return

    if getattr(item, "masked_evidence_only", False):
        capture = getattr(item, "masked_failure_screenshot", None)
        if report.failed and capture:
            allure.attach(capture(), name="Masked failure", attachment_type=allure.attachment_type.PNG)
        return

    status = "passed" if report.passed else "failure"
    allure.attach(
        page.screenshot(full_page=True),
        name=f"{item.name}_{status}",
        attachment_type=allure.attachment_type.PNG
    )


def _write_allure_metadata(results_dir, browsers):
    browser_names = {"chromium": "Chromium", "firefox": "Firefox", "webkit": "WebKit"}
    environment = {
        "Project": "BNTYY Automation",
        "Framework": "Python Playwright",
        r"Test\ Runner": "Pytest",
        "Browser": ", ".join(browser_names[browser] for browser in browsers),
        "Environment": "Configured test environment",
        "Reporting": "Allure",
    }
    (results_dir / "environment.properties").write_text(
        "".join(f"{key}={value}\n" for key, value in environment.items()),
        encoding="utf-8",
    )

    # Match specific infrastructure and automation symptoms before product assertions.
    categories = [
        {
            "name": "Infrastructure issues",
            "matchedStatuses": ["failed", "broken"],
            "messageRegex": (
                r"(?is).*(?:net::ERR_(?:CONNECTION_[A-Z_]+|NAME_NOT_RESOLVED|"
                r"INTERNET_DISCONNECTED|PROXY_CONNECTION_FAILED|"
                r"CERT_[A-Z_]+|TIMED_OUT)|connection refused|"
                r"temporary failure in name resolution|executable doesn't exist).*"
            ),
        },
        {
            "name": "Automation defects",
            "matchedStatuses": ["failed", "broken"],
            "messageRegex": (
                r"(?is).*(?:strict mode violation|invalid selector|"
                r"error while parsing selector|configure the credentials|"
                r"\b(?:TypeError|AttributeError|NameError|ImportError|"
                r"ModuleNotFoundError|FixtureLookupError)\b).*"
            ),
        },
        {
            "name": "Product defects",
            "matchedStatuses": ["failed"],
        },
    ]
    executor = {
        "name": "Local Pytest",
        "type": "local",
        "reportName": "BNTYY Automation",
    }
    for filename, data in (("categories.json", categories), ("executor.json", executor)):
        (results_dir / filename).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# Auto report opened when execution finished
def pytest_sessionfinish(session, exitstatus):
    config = session.config
    results_option = config.getoption("allure_report_dir", default=None)
    if config.option.collectonly or hasattr(config, "workerinput") or not results_option:
        return

    results_dir = Path(results_option).resolve()
    if not any(results_dir.glob("*-result.json")):
        print("No Allure results found.")
        return

    project_root = Path(__file__).resolve().parent.parent
    report_dir = project_root / "reports" / "allure-report"
    allure_cmd = r"C:\Tools\allure-2.46.1\bin\allure.bat"

    try:
        _write_allure_metadata(results_dir, config.getoption("browser") or ["chromium"])
        subprocess.run(
            [
                allure_cmd,
                "generate",
                str(results_dir),
                "--clean",
                "-o",
                str(report_dir)
            ],
            check=True,
            shell=True
        )

        subprocess.Popen(
            [allure_cmd, "open", str(report_dir)],
            shell=True
        )

        print("Allure report generated and opened successfully.")

    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Failed to generate or open Allure report: {error}")
