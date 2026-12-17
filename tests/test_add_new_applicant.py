import json
import os
from base64 import b64decode
from datetime import date
from pathlib import Path
from secrets import randbelow

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError, expect

from config.settings import ADMIN_CAPTCHA, ADMIN_PASSWORD, ADMIN_USERNAME
from pages.add_new_applicant_page import AddNewApplicantPage
from pages.admin_navigation_page import AdminNavigationPage
from pages.login_page import LoginPage
from pages.application_verification_page import ApplicationVerificationPage
from utilities.test_data_generator import (
    birth_date_for_age as _birth_date_for_age,
    generate_registration_data,
    generate_spouse_data,
)
from config.settings import DISTRICT_USERNAME, DISTRICT_PASSWORD, DISTRICT_CAPTCHA


pytestmark = pytest.mark.regression

DATA_PATH = Path(__file__).resolve().parents[1] / "test_data" / "add_new_applicant.json"
with DATA_PATH.open(encoding="utf-8") as data_file:
    APPLICANT_TEST_DATA = json.load(data_file)

APPLICATION_TYPES = APPLICANT_TEST_DATA["application_types"]


@allure.id("TS_04_ANA_01")
@allure.title("[TS_04_ANA_01] Verify New Application form is displayed")
def test_new_application_form_is_displayed(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group()
    applicant.select_application_type(APPLICATION_TYPES["individual"])
    applicant.verify_applicant_form()
    applicant.verify_individual_sections()
    applicant.verify_payment_section_hidden()


@allure.id("TS_04_ANA_02")
@allure.title("[TS_04_ANA_02] Verify Scheme dropdown selection in New Application form")
def test_scheme_dropdown_selection(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    scheme_name = APPLICANT_TEST_DATA["scheme"]
    applicant.verify_page_heading()
    applicant.select_scheme(scheme_name)
    applicant.verify_selected_scheme(scheme_name)
    applicant.verify_trip_group_visible()


@allure.id("BNTTY-ANA_037")
@allure.title("[BNTTY-ANA_037] Verify Trip Group and Application Type dropdowns ({application_type})")
@pytest.mark.parametrize("application_type", list(APPLICATION_TYPES.values()))
def test_trip_group_and_application_type_dropdowns(page, application_type):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(application_type)
    applicant.verify_selected_application_type(application_type)


@allure.id("BNTTY_ANA_039")
@allure.title("[BNTTY_ANA_039] Verify confirmation popup when changing application type")
def test_change_application_type_confirmation_popup(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["individual"])
    applicant.request_application_type_change()
    applicant.verify_application_type_change_confirmation()


@allure.id("BNTTY_ANA_040")
@allure.title("[BNTTY_ANA_040] Verify No, cancel! preserves the Individual application form")
def test_cancel_application_type_change_preserves_individual_form(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    scheme = APPLICANT_TEST_DATA["scheme"]
    trip_group = APPLICANT_TEST_DATA["trip_group"]
    application_type = APPLICATION_TYPES["individual"]
    applicant.verify_page_heading()
    applicant.select_scheme(scheme)
    applicant.select_trip_group(trip_group)
    applicant.select_application_type(application_type)
    applicant.request_application_type_change()
    applicant.cancel_application_type_change()

    applicant.verify_applicant_form()
    applicant.verify_individual_sections()
    applicant.verify_selected_scheme(scheme)
    applicant.verify_selected_trip_group(trip_group)
    applicant.verify_selected_application_type(application_type)


@allure.id("BNTTY_ANA_041")
@allure.title("[BNTTY_ANA_041] Verify Yes, Change it! resets the New Applicant Form")
def test_confirm_application_type_change_resets_applicant_form(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["individual"])
    applicant.request_application_type_change()
    applicant.confirm_application_type_change()
    applicant.verify_initial_applicant_form()


@allure.id("BNTTY_ANA_042")
@allure.title("[BNTTY_ANA_042] Verify fields displayed in the Individual Application Form")
def test_individual_application_form_fields_are_displayed(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)

    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["individual"])
    applicant.verify_applicant_form()
    applicant.verify_individual_sections()
    applicant.verify_individual_personal_fields()
    applicant.verify_individual_address_fields()
    applicant.verify_individual_identification_fields()
    applicant.verify_individual_communication_fields()


@allure.id("BNTTY_ANA_043")
@allure.title("[BNTTY_ANA_043] Verify blank mandatory fields prevent Individual application submission")
def test_individual_application_rejects_blank_required_fields(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)
    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["individual"])
    applicant.verify_applicant_form()
    applicant.verify_required_fields_on_blank_submit()


@allure.id("BNTTY_ANA_044")
@allure.title("[BNTTY_ANA_044] Verify Individual applications skip Spouse Details")
def test_individual_application_skips_spouse_details(page):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)
    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["individual"])

    fields = {
        **APPLICANT_TEST_DATA["required_individual_fields"],
        **APPLICANT_TEST_DATA["individual_attendant_fields"],
    }
    image = APPLICANT_TEST_DATA["sample_image"]
    sample_image = {
        "name": image["name"],
        "mimeType": image["mime_type"],
        "buffer": b64decode(image["base64"], validate=True),
    }
    applicant.enter_applicant_name(APPLICANT_TEST_DATA["valid_applicant_name"])
    applicant.fill_other_required_individual_fields(fields, sample_image)
    applicant.click_next()
    applicant.verify_individual_attendant_step_without_spouse()


@allure.id("BNTTY_ANA_045")
@allure.title("[BNTTY_ANA_045] Verify {application_type} rejects applicant age {age}")
@pytest.mark.parametrize("application_type", list(APPLICATION_TYPES.values()))
@pytest.mark.parametrize("age", APPLICANT_TEST_DATA["invalid_applicant_ages"])
def test_application_rejects_invalid_applicant_age(page, application_type, age):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)
    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(application_type)

    birth_date = date(date.today().year - age, 1, 1)
    applicant.verify_invalid_applicant_birth_date(birth_date.isoformat())


@allure.id("BNTYY_ANA_046")
@allure.title("[BNTYY_ANA_046] Verify Individual Attendant tab visibility at age {param_id}")
@pytest.mark.parametrize(
    "scenario",
    APPLICANT_TEST_DATA["attendant_age_boundaries"],
    ids=lambda scenario: str(scenario["age"]),
)
def test_individual_attendant_tab_age_boundary(page, scenario):
    assert ADMIN_USERNAME and ADMIN_PASSWORD and ADMIN_CAPTCHA, (
        "Configure the credentials and CAPTCHA for State User in settings."
    )
    LoginPage(page).login_as_admin(ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_CAPTCHA)
    AdminNavigationPage(page).click_add_new_applicant()

    applicant = AddNewApplicantPage(page)
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["individual"])

    today = date.today()
    age = scenario["age"]
    birth_date = _birth_date_for_age(today, age)
    fields = {
        **APPLICANT_TEST_DATA["required_individual_fields"],
        "date_of_birth": birth_date.isoformat(),
        "aadhaar_number": scenario["aadhaar_number"],
        "mobile_number": scenario["mobile_number"],
        "rural_address": scenario["rural_address"],
    }
    image = APPLICANT_TEST_DATA["sample_image"]
    photo = {
        "name": image["name"],
        "mimeType": image["mime_type"],
        "buffer": b64decode(image["base64"], validate=True),
    }
    applicant.enter_applicant_name(scenario["name"])
    applicant.fill_other_required_individual_fields(fields, photo)
    applicant.verify_attendant_age_boundary(age, scenario["expected_visible"])


@allure.id("BNTYY_ANA_047")
@allure.title("[BNTYY_ANA_047] Verify Couple Attendant tab for ages {param_id}")
@pytest.mark.parametrize(
    ("main_age", "spouse_age", "expected_visible"),
    [
        (69, 69, False),
        (70, 69, True),
        (69, 70, True),
        (70, 70, True),
    ],
    ids=["69-69", "70-69", "69-70", "70-70"],
)
def test_couple_attendant_tab_age_boundary(admin_page, main_age, spouse_age, expected_visible):
    AdminNavigationPage(admin_page).click_add_new_applicant()
    applicant = AddNewApplicantPage(admin_page)
    applicant.verify_page_heading()
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES["couple"])

    today = date.today()
    main_fields = {
        **APPLICANT_TEST_DATA["required_individual_fields"],
        "date_of_birth": _birth_date_for_age(today, main_age).isoformat(),
    }
    spouse_fields = {
        **APPLICANT_TEST_DATA["couple_test_spouse"],
        "date_of_birth": _birth_date_for_age(today, spouse_age).isoformat(),
    }
    image = APPLICANT_TEST_DATA["sample_image"]
    photo = {
        "name": image["name"],
        "mimeType": image["mime_type"],
        "buffer": b64decode(image["base64"], validate=True),
    }
    applicant.enter_applicant_name(APPLICANT_TEST_DATA["valid_applicant_name"])
    applicant.fill_other_required_individual_fields(main_fields, photo)
    applicant.click_next()
    applicant.fill_spouse_details(spouse_fields, photo)
    applicant.verify_spouse_age(spouse_age)
    applicant.verify_attendant_age_boundary(main_age, expected_visible)


def _open_attendant_selection(admin_page, application_type, age):
    AdminNavigationPage(admin_page).click_add_new_applicant()
    applicant = AddNewApplicantPage(admin_page)
    applicant.select_scheme(APPLICANT_TEST_DATA["scheme"])
    applicant.select_trip_group(APPLICANT_TEST_DATA["trip_group"])
    applicant.select_application_type(APPLICATION_TYPES[application_type])

    today = date.today()
    scenario = next(row for row in APPLICANT_TEST_DATA["attendant_age_boundaries"]
                    if row["age"] == age)
    fields = {
        **APPLICANT_TEST_DATA["required_individual_fields"],
        "date_of_birth": _birth_date_for_age(today, age).isoformat(),
        "aadhaar_number": scenario["aadhaar_number"],
        "mobile_number": f"900{randbelow(10_000_000):07d}",
        "rural_address": scenario["rural_address"],
    }
    image = APPLICANT_TEST_DATA["sample_image"]
    photo = {
        "name": image["name"],
        "mimeType": image["mime_type"],
        "buffer": b64decode(image["base64"], validate=True),
    }
    applicant.enter_applicant_name(scenario["name"])
    applicant.fill_other_required_individual_fields(fields, photo)
    expect(applicant.applicant_age).to_have_value(str(age))
    applicant.click_next()
    if application_type == "couple":
        spouse = {
            **APPLICANT_TEST_DATA["couple_test_spouse"],
            "date_of_birth": _birth_date_for_age(today, 70).isoformat(),
        }
        applicant.fill_spouse_details(spouse, photo)
        expect(applicant.spouse_age).to_have_value("70")
        applicant.click_next()
    return applicant


def _verify_no_attendant(applicant):
    expect(applicant.attendant_choice).to_be_visible()
    applicant.decline_attendant()
    expect(applicant.selected_attendant_option).to_have_text("No")
    expect(applicant.visible_attendant_details).to_have_count(0)
    for field in applicant.attendant_payment_fields:
        expect(field).to_be_attached()
        expect(field).to_be_hidden()
    expect(applicant.visible_attendant_errors).to_have_count(0)
    expect(applicant.attendant_choice).to_be_visible()
    expect(applicant.selected_attendant_option).to_have_text("No")


@allure.id("BNTYY_ANA_048")
@allure.title("[BNTYY_ANA_048] Individual application with no attendant")
def test_BNTYY_ANA_048_individual_no_attendant(admin_page):
    _verify_no_attendant(_open_attendant_selection(admin_page, "individual", 70))


@allure.id("BNTYY_ANA_049")
@allure.title("[BNTYY_ANA_049] Couple application with no attendant")
def test_BNTYY_ANA_049_couple_no_attendant(admin_page):
    _verify_no_attendant(_open_attendant_selection(admin_page, "couple", 71))


def _assert_registration_ready(applicant, addresses, fields, attendant):
    allure.attach(json.dumps(addresses), "Selected addresses", allure.attachment_type.JSON)
    for address in addresses.values():
        assert address[0] == fields["district"] and all(address), address
        assert all(not label.lower().startswith("select") for label in address), address

    expect(applicant.applicant_age).to_have_value("71")
    expect(applicant.attendant_choice).to_be_visible()
    expect(applicant.attendant_heading).to_be_visible()
    expect(applicant.selected_attendant_option).to_have_text("Yes")
    valid, errors, values = applicant.review_registration()
    assert valid and not errors, errors
    assert values["amount"], "Missing draft amount"
    assert values["name"] == APPLICANT_TEST_DATA["valid_applicant_name"]
    assert values["mobile"] == fields["mobile_number"]
    assert values["village"] == attendant["village"]
    assert values["attendant"] == attendant["name"]
    assert values["attendant_age"] == "35"
    assert values["draft"] == attendant["draft"]
    expect(applicant.submit_button).to_be_visible()
    expect(applicant.submit_button).to_be_enabled()


@allure.id("BNTYY_ANA_050")
@allure.title("[BNTYY_ANA_050] Verify Admin registration with attendant in both Verified Applicant Lists")
def test_BNTYY_ANA_050_registration(admin_page, request):
    request.node.masked_evidence_only = True
    data = APPLICANT_TEST_DATA
    mode = os.getenv("BNTYY_ANA_050_MODE", "recover")
    assert mode in ("recover", "submit")
    if mode == "submit":
        with allure.step("Submit one new Admin application"):
            AdminNavigationPage(admin_page).click_add_new_applicant()
            applicant = AddNewApplicantPage(admin_page)
            fields, attendant, photo = generate_registration_data(data)
            addresses = applicant.prepare_registration(data, fields, attendant, photo)
            _assert_registration_ready(applicant, addresses, fields, attendant)
            status, confirmation = applicant.submit_registration()
            assert 200 <= status < 400
            assert "Application has been submitted!" in confirmation
    else:
        with allure.step("Recover the prior Admin submission without resubmitting"):
            fields = {**data["required_individual_fields"], **data["previous_admin_submission"]}

    aadhaar = fields["aadhaar_number"]
    masked = "********" + aadhaar[-4:]
    allure.attach(masked, "Applicant Aadhaar", allure.attachment_type.TEXT)
    expected = {
        "Applicant Name": data["valid_applicant_name"],
        "Aadhaar Number": masked,
        "District": fields["district"],
        "Contact Number": fields["mobile_number"],
        "Applicant Type": "Primary",
        "Scheme": data["scheme"],
        "Trip Group": data["trip_group"],
        "Age": "71",
        "Blood Group": fields["blood_group"],
        "Address": fields["rural_address"],
        "Status": "Approved",
    }
    nav = AdminNavigationPage(admin_page)
    verification = ApplicationVerificationPage(admin_page)
    for role in ("Admin", "District"):
        with allure.step(f"{role} Verified Applicant List"):
            if role == "District":
                nav.click_logout()
                if not all((DISTRICT_USERNAME, DISTRICT_PASSWORD, DISTRICT_CAPTCHA)):
                    pytest.skip("Blocked: District credentials unavailable")
                admin_page.context.clear_cookies()
                LoginPage(admin_page).login_as_district(
                    DISTRICT_USERNAME, DISTRICT_PASSWORD, DISTRICT_CAPTCHA
                )
            row, details = verification.find_verified(nav, fields["district"], aadhaar, role)
            assert {key: row[key] for key in expected} == expected
            for text in (APPLICATION_TYPES["individual"], data["valid_applicant_name"],
                         "Attendant Personal Details", data["registration_attendant"]["name"]):
                assert text in details, f"{role}: missing {text}"
            if role == "Admin":
                admin_row = row
            else:
                for key in ("Registration No.", "Gender", "Block"):
                    assert row[key] == admin_row[key], key


def _assert_verified_couple(verification, nav, role, fields, spouse, attendant):
    data = APPLICANT_TEST_DATA
    row, _ = verification.find_verified(nav, fields["district"], fields["aadhaar_number"], role)
    expected = {
        "Applicant Name": data["valid_applicant_name"],
        "District": fields["district"],
        "Contact Number": fields["mobile_number"],
        "Scheme": data["scheme"],
        "Trip Group": data["trip_group"],
        "Status": "Approved",
        "Age": "71",
    }
    assert {key: row[key] for key in expected} == expected
    people = {
        "Personal Details": {**fields, "name": data["valid_applicant_name"]},
        "Spouse Details": spouse,
        "Attendant Personal Details": attendant,
    }
    kind, actual = verification.household_details(
        {heading: person["aadhaar_number"] for heading, person in people.items()}
    )
    assert kind == APPLICATION_TYPES["couple"]
    for heading, person in people.items():
        actual[heading]["Gender :"] = actual[heading]["Gender :"].casefold()
        assert actual[heading] == {
            "Name :": person["name"],
            "Gender :": person["gender"].casefold(),
            "Date of Birth :": date.fromisoformat(person["date_of_birth"]).strftime("%m-%d-%Y"),
            "Blood Group :": person["blood_group"],
            "identity_matches": True,
        }, heading
    return row["Registration No."]


@allure.id("BNTYY_ANA_051")
@allure.title("[BNTYY_ANA_051] Admin Couple registration with spouse and attendant")
def test_BNTYY_ANA_051_couple_registration(admin_page, request):
    request.node.masked_evidence_only = True
    nav = AdminNavigationPage(admin_page)
    verification = ApplicationVerificationPage(admin_page)
    request.node.masked_failure_screenshot = verification.masked_failure_screenshot
    data = APPLICANT_TEST_DATA
    with allure.step("Check fresh applicant against the Admin Verified Applicant List"):
        fields, attendant, photo = generate_registration_data(data)
        spouse = generate_spouse_data(data, age=69)
        key = fields["aadhaar_number"]
        allure.attach("********" + key[-4:], "Applicant Aadhaar", allure.attachment_type.TEXT)
        assert verification.verified_count(nav, fields["district"], key) == 0

    with allure.step("Review Couple details, both address types and attendant payment"):
        nav.click_add_new_applicant()
        applicant = AddNewApplicantPage(admin_page)
        addresses = applicant.prepare_registration(data, fields, attendant, photo, spouse=spouse)
        assert applicant.review_spouse() == (spouse["name"], spouse["date_of_birth"], "69")
        _assert_registration_ready(applicant, addresses, fields, attendant)

    with allure.step("Submit once and capture the confirmation"):
        try:
            status, confirmation = applicant.submit_registration()
            confirmed = 200 <= status < 400 and "Application has been submitted!" in confirmation
        except PlaywrightError:
            confirmed = False
        if not confirmed:
            allure.attach(verification.masked_failure_screenshot(), "Unconfirmed response",
                          allure.attachment_type.PNG)

    failures = []
    registrations = []
    for role in ("Admin", "District"):
        with allure.step(f"Verify all three people in the {role} Verified Applicant List"):
            if role == "District":
                nav.click_logout()
                admin_page.context.clear_cookies()
                LoginPage(admin_page).login_as_district(
                    DISTRICT_USERNAME, DISTRICT_PASSWORD, DISTRICT_CAPTCHA
                )
            try:
                registrations.append(_assert_verified_couple(
                    verification, nav, role, fields, spouse, attendant
                ))
            except (AssertionError, LookupError, ValueError, PlaywrightError) as exc:
                allure.attach(verification.masked_failure_screenshot(), f"{role} failure",
                              allure.attachment_type.PNG)
                failures.append(f"{role}: {exc}" if not isinstance(exc, PlaywrightError)
                                else f"{role}: {type(exc).__name__}")
    assert confirmed, f"Submission confirmation missing. Verification failures: {failures}"
    assert not failures, failures
    assert registrations[0] == registrations[1]


@allure.id("BNTYY_ANA_052")
@allure.title("[BNTYY_ANA_052] Reject a 17-year-old attendant on a Couple application")
def test_BNTYY_ANA_052_underage_attendant(admin_page, request):
    request.node.masked_evidence_only = True
    verification = ApplicationVerificationPage(admin_page)
    request.node.masked_failure_screenshot = verification.masked_failure_screenshot
    data = APPLICANT_TEST_DATA
    with allure.step("Prepare a Couple application for ages 71 and 69 with an attendant aged 17"):
        fields, attendant, photo = generate_registration_data(data, attendant_age=17)
        spouse = generate_spouse_data(data, age=69)
        AdminNavigationPage(admin_page).click_add_new_applicant()
        applicant = AddNewApplicantPage(admin_page)

    with applicant.guard_invalid_registration() as (messages, attempts):
        with allure.step("Complete both addresses and choose Yes for an attendant"):
            addresses = applicant.prepare_registration(data, fields, attendant, photo, spouse=spouse)
            for address in addresses.values():
                assert address[0] == fields["district"]
                assert all(value and not value.lower().startswith("select") for value in address)
            expect(applicant.applicant_age).to_have_value("71")
            expect(applicant.spouse_age).to_have_value("69")
            expect(applicant.attendant_choice).to_be_visible()
            expect(applicant.selected_attendant_option).to_have_text("Yes")
            expect(applicant.attendant_heading).to_be_visible()

        with allure.step("Verify the actual age alert and rejection of the invalid DOB"):
            allure.attach("\n".join(messages), "Age validation", allure.attachment_type.TEXT)
            assert messages == ["Attendant age must be above 18 years"]
            assert applicant.attendant_birth_fields() == ("", "")
            assert not attempts

        with allure.step("Confirm Submit is blocked by the missing attendant DOB"):
            errors = applicant.attempt_invalid_registration()
            assert not attempts, "The client attempted to submit an underage application"
            expect(errors).to_have_text(["Please Enter Date."])
            expect(applicant.attendant_heading).to_be_visible()
            allure.attach(verification.masked_failure_screenshot(), "Blocked submission",
                          allure.attachment_type.PNG)
            assert not attempts, "Unexpected registration request blocked"
