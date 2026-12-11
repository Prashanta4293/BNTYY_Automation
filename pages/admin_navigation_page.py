class AdminNavigationPage:

    # Locators
    SIDEBAR = "#sidebar"
    SIDEBAR_TOGGLE = "header .toggle-sidebar-btn"
    DASHBOARD_LINK = '#sidebar-nav a[href$="/dashboard"]'
    MASTER_LINK = '#sidebar-nav a[href$="/master"]'
    WILDCARD_TATKAL_ENTRY_LINK = '#sidebar-nav a[href$="/widlcard-and-tatkal"]'
    ADD_NEW_APPLICANT_LINK = '#sidebar-nav a[href$="/add_new_applicant"]'
    ADD_TATKAL_APPLICATION_LINK = '#sidebar-nav a[href$="/add_new_applicant?tatkal=1"]'
    APPLICATION_VERIFICATION_LINK = '#sidebar-nav a[href$="/apply_list?session_value=1"]'
    VERIFIED_APPLICANTS_LINK = '#sidebar-nav a[href$="/verified_application_list?session_value=1"]'
    HEALTH_CHECKUP_LINK = '#sidebar-nav a[href$="/health-checkup"]'
    ESCORT_OFFICERS_LINK = '#sidebar-nav a[href$="/escort-officer"]'
    COACH_SEAT_ALLOCATION_LINK = '#sidebar-nav a[href$="/coach-allocation"]'
    TRAIN_CONFIGURATION_TOGGLE = '#sidebar-nav a[data-bs-target="#train-nav"]'
    TRAIN_CONFIGURATION_SUBMENU = "#train-nav"
    TRAIN_CONFIGURATION_EXPANDED = "#train-nav.collapse.show"
    TRAIN_CONFIGURATION_COLLAPSED = "#train-nav.collapse:not(.show)"
    COACH_CONFIGURATION_LINK = '#train-nav a[href$="/train-coach-configuration"]'
    SEAT_CONFIGURATION_LINK = '#train-nav a[href$="/train-seat-configuration"]'
    REPORTS_LINK = '#sidebar-nav a[href$="/final-reports"]'
    LEGACY_DATA_MOVE_LINK = '#sidebar-nav a[href$="/legacy-data"]'
    ID_CARDS_LINK = '#sidebar-nav a[href$="/i-card"]'
    ATTENDANCE_LINK = '#sidebar-nav a[href$="/attendance"]'
    POST_TRIP_ALLOCATION_LINK = '#sidebar-nav a[href$="/post-trip-action"]'
    SEND_SMS_LINK = '#sidebar-nav a[href$="/sms-send"]'
    CHECK_AADHAAR_DUPLICACY_LINK = '#sidebar-nav a[href$="/aadhaar-duplicate-check"]'
    AUDIT_REPORT_LINK = '#sidebar-nav a[href$="/audit-records"]'
    CONFIRMATION_LIST_LINK = '#sidebar-nav a[href$="/confirmation-list"]'
    PROFILE_MENU_TOGGLE = 'header a.nav-profile[data-bs-toggle="dropdown"]'
    LOGOUT_LINK = 'header a[href$="/sign_out"]'

    def __init__(self, page):
        self.page = page

    def click_sidebar_toggle(self):
        self.page.locator(self.SIDEBAR_TOGGLE).click()

    def click_dashboard(self):
        self.page.locator(self.DASHBOARD_LINK).click()

    def click_master(self):
        self.page.locator(self.MASTER_LINK).click()

    def click_wildcard_tatkal_entry(self):
        self.page.locator(self.WILDCARD_TATKAL_ENTRY_LINK).click()

    def click_add_new_applicant(self):
        self.page.locator(self.ADD_NEW_APPLICANT_LINK).click()

    def click_add_tatkal_application(self):
        self.page.locator(self.ADD_TATKAL_APPLICATION_LINK).click()

    def click_application_verification(self):
        self.page.locator(self.APPLICATION_VERIFICATION_LINK).click()

    def click_verified_applicants(self):
        self.page.locator(self.VERIFIED_APPLICANTS_LINK).click()

    def click_health_checkup(self):
        self.page.locator(self.HEALTH_CHECKUP_LINK).click()

    def click_escort_officers(self):
        self.page.locator(self.ESCORT_OFFICERS_LINK).click()

    def click_coach_seat_allocation(self):
        self.page.locator(self.COACH_SEAT_ALLOCATION_LINK).click()

    def click_train_configuration(self):
        self.page.locator(self.TRAIN_CONFIGURATION_TOGGLE).click()

    def expand_train_configuration(self):
        expanded = self.page.locator(self.TRAIN_CONFIGURATION_EXPANDED)
        if not expanded.count():
            self.click_train_configuration()
        expanded.wait_for(state="visible")

    def collapse_train_configuration(self):
        collapsed = self.page.locator(self.TRAIN_CONFIGURATION_COLLAPSED)
        if not collapsed.count():
            self.click_train_configuration()
        collapsed.wait_for(state="attached")

    def click_coach_configuration(self):
        self.expand_train_configuration()
        self.page.locator(self.COACH_CONFIGURATION_LINK).click()

    def click_seat_configuration(self):
        self.expand_train_configuration()
        self.page.locator(self.SEAT_CONFIGURATION_LINK).click()

    def click_reports(self):
        self.page.locator(self.REPORTS_LINK).click()

    def click_legacy_data_move(self):
        self.page.locator(self.LEGACY_DATA_MOVE_LINK).click()

    def click_id_cards(self):
        self.page.locator(self.ID_CARDS_LINK).click()

    def click_attendance(self):
        self.page.locator(self.ATTENDANCE_LINK).click()

    def click_post_trip_allocation(self):
        self.page.locator(self.POST_TRIP_ALLOCATION_LINK).click()

    def click_send_sms(self):
        self.page.locator(self.SEND_SMS_LINK).click()

    def click_check_aadhaar_duplicacy(self):
        self.page.locator(self.CHECK_AADHAAR_DUPLICACY_LINK).click()

    def click_audit_report(self):
        self.page.locator(self.AUDIT_REPORT_LINK).click()

    def click_confirmation_list(self):
        self.page.locator(self.CONFIRMATION_LIST_LINK).click()

    def click_profile_menu(self):
        self.page.locator(self.PROFILE_MENU_TOGGLE).click()

    def click_logout(self):
        logout = self.page.locator(self.LOGOUT_LINK)
        if not logout.is_visible():
            self.click_profile_menu()
        logout.click()
