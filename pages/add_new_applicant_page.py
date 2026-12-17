import base64
import os
import subprocess
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urljoin

import allure
from playwright.sync_api import expect


class AddNewApplicantPage:

    # Locators
    ENTRY_LINK = '#sidebar-nav a[href$="/add_new_applicant"]'
    PAGE_HEADING = "main h1"
    APPLICANT_FORM = "#myForm"
    APPLICANT_STEP = "#individual_tab"
    SPOUSE_STEP = "#spouse_tab"
    ATTENDANT_STEP = "#attendant_tab"
    SPOUSE_SECTION = "#spouse"
    ATTENDANT_SECTION = "#attendant"
    APPLICANT_RURAL_SECTION = "#i_rural"
    APPLICANT_URBAN_SECTION = "#i_urban"
    ATTENDANT_RURAL_SECTION = "#att_rural"
    ATTENDANT_URBAN_SECTION = "#att_urban"
    APPLICANT_PERSONAL_HEADING = '#myForm .tb_head:text-is("Personal Details")'
    APPLICANT_ADDRESS_HEADING = '#myForm .tb_head:text-is("Address Details")'
    IDENTIFICATION_HEADING = '#myForm .tb_head:text-is("Identification Details")'
    COMMUNICATION_HEADING = '#myForm .tb_head:text-is("Communication Details")'
    SPOUSE_HEADING = '#myForm .tb_head:text-is("Spouse Details")'
    ATTENDANT_PERSONAL_HEADING = '#myForm .tb_head:text-is("Attendant Personal Details")'
    ATTENDANT_ADDRESS_HEADING = '#myForm .tb_head:text-is("Attendant Address Details")'
    PAYMENT_HEADING = '#myForm .tb_head:text-is("Payment Details")'

    SCHEME_LABEL = 'label[for="scheme_id"]'
    SCHEME_SELECT = "#scheme_id"
    TRIP_GROUP_LABEL = 'label[for="trip_group_id"]'
    TRIP_GROUP_SELECT = "#trip_group_id"
    APPLICATION_TYPE_LABEL = 'label[for="application_type"]'
    APPLICATION_TYPE_SELECT = "#selector_tab"
    CHANGE_APPLICATION_TYPE_LABEL = 'label[for="refresh_check"]'
    CHANGE_APPLICATION_TYPE_CHECKBOX = "#refresh_check"

    APPLICANT_NAME_LABEL = 'label[for="name"]'
    APPLICANT_NAME_INPUT = "#name"
    APPLICANT_NAME_ERROR = 'label#name-error[for="name"]'
    APPLICANT_FATHER_OR_HUSBAND_NAME_LABEL = 'label[for="fathername"]'
    APPLICANT_FATHER_OR_HUSBAND_NAME_INPUT = "#fathername"
    APPLICANT_GENDER_LABEL = 'label[for="gender1"]'
    APPLICANT_GENDER_SELECT = "#gender1"
    APPLICANT_DATE_OF_BIRTH_LABEL = 'label[for="apl_dob"]'
    APPLICANT_DATE_OF_BIRTH_INPUT = "#apl_dob"
    APPLICANT_AGE_LABEL = 'label[for="ind_age"]'
    APPLICANT_AGE_INPUT = "#ind_age"
    APPLICANT_BLOOD_GROUP_LABEL = 'label[for="bldgrp1"]'
    APPLICANT_BLOOD_GROUP_SELECT = "#bldgrp1"

    APPLICANT_RURAL_LABEL = 'label[for="rural"]'
    APPLICANT_RURAL_RADIO = "#rural"
    APPLICANT_URBAN_LABEL = 'label[for="urban"]'
    APPLICANT_URBAN_RADIO = "#urban"
    APPLICANT_RURAL_ADDRESS_LABEL = 'label[for="ad_Address_Line1"]'
    APPLICANT_RURAL_ADDRESS_INPUT = "#ad_Address_Line1"
    APPLICANT_RURAL_DISTRICT_LABEL = 'label[for="district"]'
    APPLICANT_RURAL_DISTRICT_SELECT = "#district"
    APPLICANT_BLOCK_LABEL = '#i_rural label[for="Block"]'
    APPLICANT_BLOCK_SELECT = "#Block"
    APPLICANT_GRAM_PANCHAYAT_LABEL = '#i_rural label[for="gp"]'
    APPLICANT_GRAM_PANCHAYAT_SELECT = "#GPiD"
    APPLICANT_VILLAGE_LABEL = '#i_rural label[for="Village"]'
    APPLICANT_VILLAGE_INPUT = "#Village"

    APPLICANT_URBAN_ADDRESS_LABEL = 'label[for="ad_u_Address_Line1"]'
    APPLICANT_URBAN_ADDRESS_INPUT = "#ad_u_Address_Line1"
    APPLICANT_URBAN_DISTRICT_LABEL = 'label[for="district2"]'
    APPLICANT_URBAN_DISTRICT_SELECT = "#district2"
    APPLICANT_ULB_LABEL = 'label[for="ulb"]'
    APPLICANT_ULB_SELECT = "#ulb"
    APPLICANT_WARD_LABEL = 'label[for="ward"]'
    APPLICANT_WARD_SELECT = "#ward"

    APPLICANT_AADHAAR_LABEL = 'label[for="aadhar"]'
    APPLICANT_AADHAAR_INPUT = "#aadhar"
    IDENTITY_PROOF_TYPE_LABEL = 'label[for="idtype"]'
    IDENTITY_PROOF_TYPE_SELECT = "#idtype"
    FAMILY_CATEGORY_PROOF_TYPE_LABEL = 'label[for="Category"]'
    FAMILY_CATEGORY_PROOF_TYPE_SELECT = "#Category"
    APPLICANT_MOBILE_LABEL = 'label[for="phone"]'
    APPLICANT_MOBILE_INPUT = "#phone"
    APPLICANT_ALTERNATE_MOBILE_LABEL = 'label[for="phone1"]'
    APPLICANT_ALTERNATE_MOBILE_INPUT = "#phone1"
    APPLICANT_EMAIL_LABEL = 'label[for="email1"]'
    APPLICANT_EMAIL_INPUT = "#email1"

    SPOUSE_NAME_LABEL = 'label[for="sname"]'
    SPOUSE_NAME_INPUT = "#sname"
    SPOUSE_GENDER_LABEL = 'label[for="s_gender"]'
    SPOUSE_GENDER_SELECT = "#s_gender"
    SPOUSE_BLOOD_GROUP_LABEL = 'label[for="bldgrp2"]'
    SPOUSE_BLOOD_GROUP_SELECT = "#bldgrp2"
    SPOUSE_DATE_OF_BIRTH_LABEL = 'label[for="sp_dob"]'
    SPOUSE_DATE_OF_BIRTH_INPUT = "#sp_dob"
    SPOUSE_AGE_LABEL = 'label[for="spouseage"]'
    SPOUSE_AGE_INPUT = "#spouseage"
    SPOUSE_AADHAAR_LABEL = 'label[for="Spouse_Aadhar_No"]'
    SPOUSE_AADHAAR_INPUT = "#Spouse_Aadhar_No"

    ATTENDANT_NAME_LABEL = 'label[for="aname"]'
    ATTENDANT_NAME_INPUT = "#aname"
    ATTENDANT_FATHER_OR_HUSBAND_NAME_LABEL = 'label[for="fathername2"]'
    ATTENDANT_FATHER_OR_HUSBAND_NAME_INPUT = "#fathername2"
    ATTENDANT_GENDER_LABEL = 'label[for="gender2"]'
    ATTENDANT_GENDER_SELECT = "#gender2"
    ATTENDANT_DATE_OF_BIRTH_LABEL = 'label[for="at_dob"]'
    ATTENDANT_DATE_OF_BIRTH_INPUT = "#at_dob"
    ATTENDANT_AGE_LABEL = 'label[for="at_age"]'
    ATTENDANT_AGE_INPUT = "#at_age"
    ATTENDANT_BLOOD_GROUP_LABEL = 'label[for="bldgrp3"]'
    ATTENDANT_BLOOD_GROUP_SELECT = "#bldgrp3"
    ATTENDANT_AADHAAR_LABEL = 'label[for="attendantAadhar_No"]'
    ATTENDANT_AADHAAR_INPUT = "#attendantAadhar_No"
    ATTENDANT_MOBILE_LABEL = 'label[for="att_Mobile_No"]'
    ATTENDANT_MOBILE_INPUT = "#att_Mobile_No"

    ATTENDANT_RURAL_LABEL = 'label[for="a_rural"]'
    ATTENDANT_RURAL_RADIO = "#a_rural"
    ATTENDANT_URBAN_LABEL = 'label[for="a_urban"]'
    ATTENDANT_URBAN_RADIO = "#a_urban"
    ATTENDANT_RURAL_ADDRESS_LABEL = 'label[for="ad_attendantAddress_Line1"]'
    ATTENDANT_RURAL_ADDRESS_INPUT = "#ad_attendantAddress_Line1"
    ATTENDANT_RURAL_DISTRICT_LABEL = 'label[for="district3"]'
    ATTENDANT_RURAL_DISTRICT_SELECT = "#district3"
    ATTENDANT_BLOCK_LABEL = '#att_rural label[for="Block"]'
    ATTENDANT_BLOCK_SELECT = "#Block3"
    ATTENDANT_GRAM_PANCHAYAT_LABEL = '#att_rural label[for="gp"]'
    ATTENDANT_GRAM_PANCHAYAT_SELECT = "#gp3"
    ATTENDANT_VILLAGE_LABEL = '#att_rural label[for="Village"]'
    ATTENDANT_VILLAGE_INPUT = "#Village3"

    ATTENDANT_URBAN_ADDRESS_LABEL = 'label[for="ad_u_attendantAddress_Line1"]'
    ATTENDANT_URBAN_ADDRESS_INPUT = "#ad_u_attendantAddress_Line1"
    ATTENDANT_URBAN_DISTRICT_LABEL = 'label[for="district7"]'
    ATTENDANT_URBAN_DISTRICT_SELECT = "#district7"
    ATTENDANT_ULB_LABEL = 'label[for="ulb2"]'
    ATTENDANT_ULB_SELECT = "#ulb2"
    ATTENDANT_WARD_LABEL = 'label[for="ward2"]'
    ATTENDANT_WARD_SELECT = "#ward2"

    BANK_NAME_LABEL = 'label[for="bank_name"]'
    BANK_NAME_INPUT = "#bank_name"
    BANK_DRAFT_NUMBER_LABEL = 'label[for="bank_draft_no"]'
    BANK_DRAFT_NUMBER_INPUT = "#bank_draft_no"
    BANK_DRAFT_DATE_LABEL = 'label[for="b_d_date"]'
    BANK_DRAFT_DATE_INPUT = "#b_d_date"
    BANK_DRAFT_AMOUNT_LABEL = 'label[for="b_amount"]'
    BANK_DRAFT_AMOUNT_INPUT = "#b_amount"
    BANK_DRAFT_UPLOAD_LABEL = 'label[for="ddFile"]'
    BANK_DRAFT_UPLOAD = "#ddFile"

    APPLICANT_PHOTO_LABEL = '#myForm label:not(#spouse *, #attendant *):has-text("Passport Size Photo")'
    APPLICANT_PHOTO_UPLOAD = "#aplFile"
    SPOUSE_PHOTO_LABEL = '#spouse label:has-text("Passport Size Photo")'
    SPOUSE_PHOTO_UPLOAD = "#spFile"
    ATTENDANT_PHOTO_LABEL = '#attendant label:has-text("Passport Size Photo")'
    ATTENDANT_PHOTO_UPLOAD = "#attFile"
    IDENTITY_PROOF_LABEL = '#myForm label:has-text("Identity Proof Document")'
    IDENTITY_PROOF_UPLOAD = "#formFileI"
    FAMILY_CATEGORY_PROOF_LABEL = '#myForm label:has-text("Family Category Proof Document")'
    FAMILY_CATEGORY_PROOF_UPLOAD = "#formFile"
    SPOUSE_AADHAAR_DOCUMENT_LABEL = '#spouse label:has-text("Upload Aadhar Document")'
    SPOUSE_AADHAAR_DOCUMENT_UPLOAD = "#sad_formFileI"
    MARRIAGE_PROOF_LABEL = '#spouse label:has-text("Marriage Proof Document")'
    MARRIAGE_PROOF_UPLOAD = "#mrg_proof_formFileI"
    APPLICANT_RESIDENCE_LABEL = '#myForm label[for="area"]:not(#attendant *)'
    ATTENDANT_RESIDENCE_LABEL = '#attendant label[for="area"]'
    ATTENDANT_CHOICE_LABEL = '#attendant label:has-text("Do You Wish to Avail Attendant for Pilgrimage?")'
    ATTENDANT_CHOICE_SELECT = "#ind_yes_no"
    ATTENDANT_NOTE = '#attendant .mb-2:text-is("Note:")'
    ATTENDANT_NOTE_ITEMS = "#attendant li"
    APPLICANT_PHOTO_PREVIEW = "#apl-img"
    SPOUSE_PHOTO_PREVIEW = "#sp-img"
    ATTENDANT_PHOTO_PREVIEW = "#att-img"
    PREVIOUS_BUTTON = "#form_prev"
    NEXT_BUTTON = "#form_next"
    SUBMIT_BUTTON = "#form_submit"

    def __init__(self, page):
        self.page = page

    def verify_page_heading(self):
        heading = self.page.locator(self.PAGE_HEADING)
        expect(heading).to_be_visible()
        expect(heading).to_have_text("New Applicant Form")

    def select_scheme(self, scheme_name):
        self.page.wait_for_load_state("load")
        self.page.locator(self.SCHEME_SELECT).select_option(label=scheme_name)

    def verify_selected_scheme(self, scheme_name):
        selected_option = self.page.locator(self.SCHEME_SELECT).locator("option:checked")
        expect(selected_option).to_have_text(scheme_name)

    def verify_trip_group_visible(self):
        expect(self.page.locator(self.TRIP_GROUP_SELECT)).to_be_visible()

    def select_trip_group(self, trip_group_name=None):
        trip_group = self.page.locator(self.TRIP_GROUP_SELECT)
        expect(trip_group).to_be_visible()
        if trip_group_name is not None:
            trip_group.select_option(label=trip_group_name)
            self.verify_selected_trip_group(trip_group_name)
            return

        option = trip_group.locator('option[value]:not([value=""]):enabled').first
        expect(option).to_be_attached()
        trip_group.select_option(value=option.get_attribute("value"))

    def verify_selected_trip_group(self, trip_group_name):
        selected_option = self.page.locator(self.TRIP_GROUP_SELECT).locator("option:checked")
        expect(selected_option).to_have_text(trip_group_name)

    def select_application_type(self, application_type):
        dropdown = self.page.locator(self.APPLICATION_TYPE_SELECT)
        expect(dropdown).to_be_visible()
        dropdown.select_option(label=application_type)

    def verify_selected_application_type(self, application_type):
        selected_option = self.page.locator(self.APPLICATION_TYPE_SELECT).locator(
            "option:checked"
        )
        expect(selected_option).to_have_text(application_type)

    def request_application_type_change(self):
        self.page.locator(self.CHANGE_APPLICATION_TYPE_LABEL).click()

    def verify_application_type_change_confirmation(self):
        dialog = self.page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        expect(dialog.get_by_role("heading", name="Are you sure?", exact=True)).to_be_visible()
        expect(dialog.get_by_text("You won't be able to revert this!", exact=True)).to_be_visible()
        expect(dialog.get_by_role("button", name="Yes, Change it!", exact=True)).to_be_visible()
        expect(dialog.get_by_role("button", name="No, cancel!", exact=True)).to_be_visible()

    def cancel_application_type_change(self):
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="No, cancel!", exact=True).click()
        expect(dialog).to_be_hidden()

    def confirm_application_type_change(self):
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Yes, Change it!", exact=True).click()
        expect(dialog).to_be_hidden()

    def verify_initial_applicant_form(self):
        self.verify_page_heading()
        self.verify_applicant_form()
        scheme = self.page.locator(self.SCHEME_SELECT)
        expect(scheme).to_be_visible()
        expect(scheme).to_be_enabled()
        expect(scheme).to_have_value("")
        expect(self.page.locator(self.TRIP_GROUP_SELECT)).to_be_hidden()
        expect(self.page.locator(self.APPLICATION_TYPE_SELECT)).to_be_hidden()

    def verify_applicant_form(self):
        expect(self.page.locator(self.APPLICANT_FORM)).to_be_visible()

    def verify_individual_sections(self):
        for section in (
            self.APPLICANT_STEP,
            self.APPLICANT_PERSONAL_HEADING,
            self.APPLICANT_ADDRESS_HEADING,
            self.IDENTIFICATION_HEADING,
            self.COMMUNICATION_HEADING,
        ):
            expect(self.page.locator(section), f"Expected {section} to be visible.").to_be_visible()

    def enter_applicant_name(self, name):
        self.page.locator(self.APPLICANT_NAME_INPUT).fill(name)

    def verify_applicant_name(self, name):
        expect(self.page.locator(self.APPLICANT_NAME_INPUT)).to_have_value(name)

    def fill_other_required_individual_fields(self, fields, photo):
        self.page.locator(self.APPLICANT_FATHER_OR_HUSBAND_NAME_INPUT).fill(fields["father_or_husband_name"])
        self.page.locator(self.APPLICANT_GENDER_SELECT).select_option(label=fields["gender"])
        self.page.locator(self.APPLICANT_PHOTO_UPLOAD).set_input_files(photo)
        self.page.locator(self.APPLICANT_DATE_OF_BIRTH_INPUT).fill(fields["date_of_birth"])
        self.page.locator(self.APPLICANT_BLOOD_GROUP_SELECT).select_option(label=fields["blood_group"])
        self.page.locator(self.APPLICANT_RURAL_RADIO).check()
        self.page.locator(self.APPLICANT_RURAL_ADDRESS_INPUT).fill(fields["rural_address"])
        self.page.locator(self.APPLICANT_RURAL_DISTRICT_SELECT).select_option(label=fields["district"])
        self._select_first_available_option(self.APPLICANT_BLOCK_SELECT)
        self._select_first_available_option(self.APPLICANT_GRAM_PANCHAYAT_SELECT)

        self.page.locator(self.APPLICANT_AADHAAR_INPUT).fill(fields["aadhaar_number"])
        self.page.locator(self.IDENTITY_PROOF_TYPE_SELECT).select_option(label=fields["identity_proof_type"])
        self.page.locator(self.IDENTITY_PROOF_UPLOAD).set_input_files(photo)
        self._select_first_available_option(self.FAMILY_CATEGORY_PROOF_TYPE_SELECT)
        self.page.locator(self.FAMILY_CATEGORY_PROOF_UPLOAD).set_input_files(photo)
        self.page.locator(self.APPLICANT_MOBILE_INPUT).fill(fields["mobile_number"])

    def _select_first_available_option(self, selector):
        dropdown = self.page.locator(selector)
        option = dropdown.locator('option[value]:not([value=""]):enabled').first
        expect(option, f"Expected an enabled option in {selector}.").to_be_attached()
        dropdown.select_option(value=option.get_attribute("value"))

    def verify_required_fields_on_blank_submit(self):
        required_fields = (
            (self.APPLICANT_NAME_INPUT, "Please Enter Name."),
            (self.APPLICANT_FATHER_OR_HUSBAND_NAME_INPUT, "Please Enter Father Name or Husband Name."),
            (self.APPLICANT_GENDER_SELECT, "Please Select Gender."),
            (self.APPLICANT_PHOTO_UPLOAD, "Please choose a file."),
            (self.APPLICANT_DATE_OF_BIRTH_INPUT, "Please Select Date of Birth."),
            (self.APPLICANT_BLOOD_GROUP_SELECT, "Please Select Blood Group."),
            (self.APPLICANT_RURAL_ADDRESS_INPUT, "Enter Your Address"),
            (self.APPLICANT_RURAL_DISTRICT_SELECT, "Please choose District."),
            (self.APPLICANT_BLOCK_SELECT, "Please Select Block"),
            (self.APPLICANT_GRAM_PANCHAYAT_SELECT, "Please Select Gram Panchayat."),
            (self.APPLICANT_AADHAAR_INPUT, "Please Enter Your Aadhar Number"),
            (self.IDENTITY_PROOF_TYPE_SELECT, "Please Select Identity Proof Type."),
            (self.IDENTITY_PROOF_UPLOAD, "Please choose a file."),
            (self.FAMILY_CATEGORY_PROOF_TYPE_SELECT, "Please Select Family Category Proof Type."),
            (self.FAMILY_CATEGORY_PROOF_UPLOAD, "Please choose a file."),
            (self.APPLICANT_MOBILE_INPUT, "Please Enter Your Mobile Number"),
        )
        self._verify_submit_validation(
            (f'label.error[for="{selector.removeprefix("#")}"]', message)
            for selector, message in required_fields
        )

    def verify_name_required_on_submit(self):
        self.verify_applicant_name("")
        self._verify_submit_validation(((self.APPLICANT_NAME_ERROR, "Please Enter Name."),))

    def _verify_submit_validation(self, expected_errors):
        form = self.page.locator(self.APPLICANT_FORM)
        action = form.get_attribute("action")
        assert action, "The applicant form has no submission action."
        submission_url = urljoin(self.page.url, action)
        attempted_submissions = []

        def block_submission(route):
            attempted_submissions.append(route.request.method)
            route.abort()

        self.page.route(submission_url, block_submission)
        self.page.locator(self.SUBMIT_BUTTON).click()
        for selector, message in expected_errors:
            error = form.locator(selector)
            expect(error).to_be_visible()
            expect(error).to_have_text(message)
        assert not attempted_submissions, "The form attempted to submit with missing required fields."

    def verify_individual_personal_fields(self):
        for selector in (
            self.APPLICANT_NAME_LABEL,
            self.APPLICANT_NAME_INPUT,
            self.APPLICANT_FATHER_OR_HUSBAND_NAME_LABEL,
            self.APPLICANT_FATHER_OR_HUSBAND_NAME_INPUT,
            self.APPLICANT_GENDER_LABEL,
            self.APPLICANT_GENDER_SELECT,
            self.APPLICANT_PHOTO_LABEL,
            self.APPLICANT_PHOTO_UPLOAD,
            self.APPLICANT_DATE_OF_BIRTH_LABEL,
            self.APPLICANT_DATE_OF_BIRTH_INPUT,
            self.APPLICANT_AGE_LABEL,
            self.APPLICANT_AGE_INPUT,
            self.APPLICANT_BLOOD_GROUP_LABEL,
            self.APPLICANT_BLOOD_GROUP_SELECT,
        ):
            expect(self.page.locator(selector)).to_be_visible()

    def verify_individual_address_fields(self):
        for selector in (
            self.APPLICANT_RESIDENCE_LABEL,
            self.APPLICANT_RURAL_LABEL,
            self.APPLICANT_RURAL_RADIO,
            self.APPLICANT_URBAN_LABEL,
            self.APPLICANT_URBAN_RADIO,
            self.APPLICANT_RURAL_ADDRESS_LABEL,
            self.APPLICANT_RURAL_ADDRESS_INPUT,
            self.APPLICANT_RURAL_DISTRICT_LABEL,
            self.APPLICANT_RURAL_DISTRICT_SELECT,
            self.APPLICANT_BLOCK_LABEL,
            self.APPLICANT_BLOCK_SELECT,
            self.APPLICANT_GRAM_PANCHAYAT_LABEL,
            self.APPLICANT_GRAM_PANCHAYAT_SELECT,
            self.APPLICANT_VILLAGE_LABEL,
            self.APPLICANT_VILLAGE_INPUT,
        ):
            expect(self.page.locator(selector)).to_be_visible()

        self.page.locator(self.APPLICANT_URBAN_RADIO).check()
        for selector in (
            self.APPLICANT_URBAN_ADDRESS_LABEL,
            self.APPLICANT_URBAN_ADDRESS_INPUT,
            self.APPLICANT_URBAN_DISTRICT_LABEL,
            self.APPLICANT_URBAN_DISTRICT_SELECT,
            self.APPLICANT_ULB_LABEL,
            self.APPLICANT_ULB_SELECT,
            self.APPLICANT_WARD_LABEL,
            self.APPLICANT_WARD_SELECT,
        ):
            expect(self.page.locator(selector)).to_be_visible()

    def verify_individual_identification_fields(self):
        for selector in (
            self.APPLICANT_AADHAAR_LABEL,
            self.APPLICANT_AADHAAR_INPUT,
            self.IDENTITY_PROOF_TYPE_LABEL,
            self.IDENTITY_PROOF_TYPE_SELECT,
            self.IDENTITY_PROOF_LABEL,
            self.IDENTITY_PROOF_UPLOAD,
            self.FAMILY_CATEGORY_PROOF_TYPE_LABEL,
            self.FAMILY_CATEGORY_PROOF_TYPE_SELECT,
            self.FAMILY_CATEGORY_PROOF_LABEL,
            self.FAMILY_CATEGORY_PROOF_UPLOAD,
        ):
            expect(self.page.locator(selector)).to_be_visible()

    def verify_individual_communication_fields(self):
        for selector in (
            self.APPLICANT_MOBILE_LABEL,
            self.APPLICANT_MOBILE_INPUT,
            self.APPLICANT_ALTERNATE_MOBILE_LABEL,
            self.APPLICANT_ALTERNATE_MOBILE_INPUT,
            self.APPLICANT_EMAIL_LABEL,
            self.APPLICANT_EMAIL_INPUT,
        ):
            expect(self.page.locator(selector)).to_be_visible()

    def verify_payment_section_hidden(self):
        heading = self.page.locator(self.PAYMENT_HEADING)
        expect(heading).to_be_attached()
        expect(heading).to_be_hidden()

    def click_next(self):
        self.page.locator(self.NEXT_BUTTON).click()

    @property
    def attendant_choice(self):
        return self.page.locator(self.ATTENDANT_CHOICE_SELECT)

    def decline_attendant(self):
        self.attendant_choice.select_option(label="No")
        self.attendant_choice.blur()

    @property
    def selected_attendant_option(self):
        return self.attendant_choice.locator("option:checked")

    @property
    def attendant_details(self):
        return self.page.locator(self.ATTENDANT_SECTION).locator(
            ".tb_head, input, select:not(#ind_yes_no), textarea"
        )

    @property
    def attendant_payment_fields(self):
        return [self.page.locator(selector) for selector in (
            self.PAYMENT_HEADING, self.BANK_NAME_INPUT, self.BANK_DRAFT_NUMBER_INPUT,
            self.BANK_DRAFT_DATE_INPUT, self.BANK_DRAFT_AMOUNT_INPUT, self.BANK_DRAFT_UPLOAD,
        )]

    @property
    def visible_attendant_errors(self):
        return self.page.locator(
            "#attendant :is(.error, .invalid-feedback, .is-invalid, [aria-invalid=true], "
            "[role=alert], :invalid):visible, "
            "#attendant :text-matches('required|mandatory|please (enter|select|upload)', 'i'):visible, "
            ":is(.swal2-popup, .toast, [role=alert]):visible"
        )

    @property
    def visible_attendant_details(self):
        return self.attendant_details.filter(visible=True)

    @property
    def applicant_age(self):
        return self.page.locator(self.APPLICANT_AGE_INPUT)

    @property
    def spouse_age(self):
        return self.page.locator(self.SPOUSE_AGE_INPUT)

    def verify_individual_attendant_step_without_spouse(self):
        expect(self.page.locator(self.ATTENDANT_CHOICE_SELECT)).to_be_visible()
        expect(self.page.locator(self.SPOUSE_STEP)).to_be_hidden()
        expect(self.page.locator(self.SPOUSE_SECTION)).to_be_hidden()

    def fill_spouse_details(self, fields, photo):
        expect(self.page.locator(self.SPOUSE_SECTION)).to_be_visible()
        self.page.locator(self.SPOUSE_NAME_INPUT).fill(fields["name"])
        self.page.locator(self.SPOUSE_GENDER_SELECT).select_option(label=fields["gender"])
        self.page.locator(self.SPOUSE_DATE_OF_BIRTH_INPUT).fill(fields["date_of_birth"])
        self.page.locator(self.SPOUSE_BLOOD_GROUP_SELECT).select_option(label=fields["blood_group"])
        self.page.locator(self.SPOUSE_AADHAAR_INPUT).fill(fields["aadhaar_number"])
        for selector in (
            self.SPOUSE_PHOTO_UPLOAD,
            self.SPOUSE_AADHAAR_DOCUMENT_UPLOAD,
            self.MARRIAGE_PROOF_UPLOAD,
        ):
            self.page.locator(selector).set_input_files(photo)

    def verify_spouse_age(self, expected_age):
        expect(self.page.locator(self.SPOUSE_AGE_INPUT)).to_have_value(str(expected_age))

    def verify_attendant_age_boundary(self, expected_age, expected_visible):
        expect(self.page.locator(self.APPLICANT_AGE_INPUT)).to_have_value(str(expected_age))
        attendant_tab = self.page.locator(self.ATTENDANT_STEP)
        expect(attendant_tab).to_be_visible(visible=expected_visible)

        if expected_visible:
            self.click_next()
            expect(self.page.locator(self.ATTENDANT_CHOICE_SELECT)).to_be_visible()
            expect(attendant_tab).to_be_visible()
        else:
            expect(self.page.locator(self.NEXT_BUTTON)).to_be_hidden()
            expect(self.page.locator(self.SUBMIT_BUTTON)).to_be_visible()

    def verify_invalid_applicant_birth_date(self, birth_date):
        birth_date_field = self.page.locator(self.APPLICANT_DATE_OF_BIRTH_INPUT)
        age_field = self.page.locator(self.APPLICANT_AGE_INPUT)
        dialogs = []

        def capture_alert(dialog):
            dialogs.append((dialog.type, dialog.message))
            try:
                self._attach_age_alert_screenshot(dialog.message)
            finally:
                dialog.dismiss()

        self.page.bring_to_front()
        self.page.on("dialog", capture_alert)
        try:
            birth_date_field.fill(birth_date)
            birth_date_field.blur()
            expect(birth_date_field).to_have_value("")
            expect(age_field).to_have_value("")
        finally:
            self.page.remove_listener("dialog", capture_alert)

        assert dialogs == [("alert", "Applicant age should be in between 60 to 75 years")]


    def _attach_age_alert_screenshot(self, message):
        script = Path(__file__).resolve().parents[1] / "utilities" / "capture_browser_alert.ps1"
        try:
            capture = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script.read_text(encoding="utf-8")],
                env={**os.environ, "BNTYY_ALERT_MESSAGE": message},
                capture_output=True,
                check=True,
                timeout=15,
            )
            screenshot = base64.b64decode(capture.stdout.strip(), validate=True)
            assert screenshot.startswith(b"\x89PNG\r\n\x1a\n"), "Expected PNG screenshot bytes."
        except (OSError, subprocess.SubprocessError, ValueError, AssertionError) as error:
            reason = (getattr(error, "stderr", None) or b"").decode(errors="replace").strip()
            allure.attach(
                f"{message}\nScreenshot unavailable: {reason or error}",
                name="Age validation alert capture error",
                attachment_type=allure.attachment_type.TEXT,
            )
            return

        allure.attach(
            screenshot,
            name="Invalid age alert popup",
            attachment_type=allure.attachment_type.PNG,
        )

    def select_urban_address(self, district, address):
        self.page.locator(self.APPLICANT_URBAN_RADIO).check()
        self.page.locator(self.APPLICANT_URBAN_ADDRESS_INPUT).fill(address)
        self.page.locator(self.APPLICANT_URBAN_DISTRICT_SELECT).select_option(label=district)
        self._select_first_available_option(self.APPLICANT_ULB_SELECT)
        self._select_first_available_option(self.APPLICANT_WARD_SELECT)
        return self._address_labels(self.APPLICANT_URBAN_DISTRICT_SELECT,
                                    self.APPLICANT_ULB_SELECT, self.APPLICANT_WARD_SELECT)

    def _address_labels(self, *selectors):
        return [self.page.locator(selector).evaluate(
            "s => s.value && s.selectedOptions[0].text.trim()"
        ) for selector in selectors]

    def complete_rural_address(self, village):
        self.page.locator(self.APPLICANT_VILLAGE_INPUT).fill(village)
        return self._address_labels(self.APPLICANT_RURAL_DISTRICT_SELECT,
                                    self.APPLICANT_BLOCK_SELECT, self.APPLICANT_GRAM_PANCHAYAT_SELECT)

    def prepare_registration(self, data, fields, attendant, photo, spouse=None):
        """Complete the selected form and leave it open for review."""
        self.select_scheme(data["scheme"])
        self.select_trip_group(data["trip_group"])
        kind = "couple" if spouse is not None else "individual"
        self.select_application_type(data["application_types"][kind])
        self.enter_applicant_name(data["valid_applicant_name"])
        urban = self.select_urban_address(fields["district"], fields["rural_address"])
        self.fill_other_required_individual_fields(fields, photo)
        rural = self.complete_rural_address(attendant["village"])
        self.click_next()
        if spouse is not None:
            self.fill_spouse_details(spouse, photo)
            self.click_next()
        self.request_attendant()
        self.fill_attendant(attendant, photo)
        return {"urban": urban, "rural": rural}

    def request_attendant(self):
        self.attendant_choice.select_option(label="Yes")

    @property
    def attendant_heading(self):
        return self.page.locator(self.ATTENDANT_PERSONAL_HEADING)

    def fill_attendant(self, details, photo):
        self.page.locator(self.ATTENDANT_NAME_INPUT).fill(details["name"])
        self.page.locator(self.ATTENDANT_FATHER_OR_HUSBAND_NAME_INPUT).fill(details["father"])
        self.page.locator(self.ATTENDANT_GENDER_SELECT).select_option(label=details["gender"])
        self.page.locator(self.ATTENDANT_PHOTO_UPLOAD).set_input_files(photo)
        self.page.locator(self.ATTENDANT_DATE_OF_BIRTH_INPUT).fill(details["date_of_birth"])
        self.page.locator(self.ATTENDANT_BLOOD_GROUP_SELECT).select_option(label=details["blood_group"])
        self.page.locator(self.ATTENDANT_AADHAAR_INPUT).fill(details["aadhaar_number"])
        self.page.locator(self.ATTENDANT_MOBILE_INPUT).fill(details["mobile_number"])
        self.page.locator(self.ATTENDANT_RURAL_RADIO).check()
        self.page.locator(self.ATTENDANT_RURAL_ADDRESS_INPUT).fill(details["rural_address"])
        self.page.locator(self.ATTENDANT_RURAL_DISTRICT_SELECT).select_option(label=details["district"])
        self._select_first_available_option(self.ATTENDANT_BLOCK_SELECT)
        self._select_first_available_option(self.ATTENDANT_GRAM_PANCHAYAT_SELECT)
        self.page.locator(self.ATTENDANT_VILLAGE_INPUT).fill(details["village"])
        self.page.locator(self.BANK_NAME_INPUT).fill(details["bank"])
        self.page.locator(self.BANK_DRAFT_NUMBER_INPUT).fill(details["draft"])
        self.page.locator(self.BANK_DRAFT_DATE_INPUT).fill(details["draft_date"])
        self.page.locator(self.BANK_DRAFT_UPLOAD).set_input_files(photo)

    @contextmanager
    def guard_invalid_registration(self):
        action = self.page.locator(self.APPLICANT_FORM).evaluate("form => form.action")
        messages, attempts = [], []

        def capture(dialog):
            messages.append(dialog.message)
            try:
                if dialog.type == "alert" and dialog.message.startswith("Attendant age"):
                    self._attach_age_alert_screenshot(dialog.message)
            finally:
                dialog.dismiss()

        def block(route):
            attempts.append(route.request.method)
            route.abort()

        self.page.bring_to_front()
        self.page.route(action, block)
        self.page.on("dialog", capture)
        try:
            yield messages, attempts
        finally:
            self.page.remove_listener("dialog", capture)
            self.page.unroute(action, block)

    def attendant_birth_fields(self):
        return (
            self.page.locator(self.ATTENDANT_DATE_OF_BIRTH_INPUT).input_value(),
            self.page.locator(self.ATTENDANT_AGE_INPUT).input_value(),
        )

    def attempt_invalid_registration(self):
        self.submit_button.click()
        return self.page.locator(self.ATTENDANT_SECTION).locator("label.error:visible")

    def review_spouse(self):
        return (
            self.page.locator(self.SPOUSE_NAME_INPUT).input_value(),
            self.page.locator(self.SPOUSE_DATE_OF_BIRTH_INPUT).input_value(),
            self.spouse_age.input_value(),
        )

    def review_registration(self):
        form = self.page.locator(self.APPLICANT_FORM)
        valid = form.evaluate("form => window.jQuery(form).valid()")
        errors = form.locator(".error:visible").all_inner_texts()
        controls = {
            "name": self.APPLICANT_NAME_INPUT,
            "mobile": self.APPLICANT_MOBILE_INPUT,
            "village": self.APPLICANT_VILLAGE_INPUT,
            "attendant": self.ATTENDANT_NAME_INPUT,
            "attendant_age": self.ATTENDANT_AGE_INPUT,
            "draft": self.BANK_DRAFT_NUMBER_INPUT,
            "amount": self.BANK_DRAFT_AMOUNT_INPUT,
        }
        values = {key: self.page.locator(selector).input_value() for key, selector in controls.items()}
        return valid, errors, values

    @property
    def submit_button(self):
        return self.page.locator(self.SUBMIT_BUTTON)


    def submit_registration(self):
        action = self.page.locator(self.APPLICANT_FORM).evaluate("form => form.action")
        with self.page.expect_response(
            lambda response: response.url == action and response.request.method == "POST",
            timeout=60000,
        ) as submission:
            self.submit_button.click()
        self.page.get_by_text("Application has been submitted!", exact=True).wait_for(timeout=60000)
        allure.attach(self.page.screenshot(full_page=True, mask=[
            self.page.locator(self.APPLICANT_AADHAAR_INPUT),
            self.page.locator(self.SPOUSE_AADHAAR_INPUT),
            self.page.locator(self.ATTENDANT_AADHAAR_INPUT),
        ]), "Submission confirmation",
                      allure.attachment_type.PNG)
        confirmation = self.page.locator("body").inner_text()
        self.page.get_by_role("button", name="OK", exact=True).click()
        return submission.value.status, confirmation
