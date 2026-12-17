import allure


class ApplicationVerificationPage:
    SEARCH = 'input[aria-controls="my_table"]'
    TABLE = "#my_table"
    RESPONSE = "**/verified_application_list_fetch*"

    def __init__(self, page):
        self.page = page

    def _load_verified(self, navigation, district):
        # Finish the initial request before filtering the full district list.
        with self.page.expect_response(self.RESPONSE) as initial:
            navigation.click_verified_applicants()
        initial.value.finished()
        search = self.page.locator(self.SEARCH)
        search.wait_for()
        district_select = self.page.locator("#dist_id")
        if district_select.is_enabled():
            district_select.select_option(label=district)
        self.page.locator("#all_record").select_option(label="Yes")
        with self.page.expect_response(self.RESPONSE) as result:
            self.page.locator("#form_next").click()
        return result.value.json()["data"]

    def verified_count(self, navigation, district, aadhaar):
        records = self._load_verified(navigation, district)
        return sum(str(item["Aadhar_No"]) == aadhaar for item in records)

    def find_verified(self, navigation, district, aadhaar, role):
        records = self._load_verified(navigation, district)
        search = self.page.locator(self.SEARCH)
        matches = [item for item in records if str(item["Aadhar_No"]) == aadhaar]
        if len(matches) != 1:
            raise LookupError(f"{role}: expected one verified applicant, found {len(matches)}")

        # The DataTables search is local. Avoid putting the key in locator traces.
        search.fill(aadhaar)
        self.page.wait_for_function("""() => {
            const rows = document.querySelectorAll('#my_table tbody tr');
            const key = document.querySelector('input[aria-controls="my_table"]').value;
            return rows.length === 1 && rows[0].cells[3]?.innerText.trim() === key;
        }""")
        table = self.page.locator(self.TABLE)
        row = table.locator("tbody tr")
        cells = row.locator("td").all_inner_texts()
        cells[3] = "********" + aadhaar[-4:]
        values = dict(zip(table.locator("thead th").all_inner_texts(), cells))
        image = self.page.screenshot(full_page=True, mask=[
            search, table.locator("tbody td:nth-child(4)")
        ])
        allure.attach(image, f"{role} verified applicant", allure.attachment_type.PNG)
        row.locator("a.view").click()
        details = self.page.locator("main").inner_text().splitlines()
        return values, {line.strip() for line in details if not any(c.isdigit() for c in line)}


    def household_details(self, identifiers):
        lines = [line.strip() for line in self.page.locator("main").inner_text().splitlines() if line.strip()]
        people = {}
        for heading, identifier in identifiers.items():
            start = lines.index(heading) + 1
            end = next((i for i in range(start, len(lines)) if lines[i].endswith(" Details")), len(lines))
            section = lines[start:end]
            people[heading] = {
                label: section[section.index(label) + 1]
                for label in ("Name :", "Gender :", "Date of Birth :", "Blood Group :")
            }
            # The main Aadhaar appears under Identification Details.
            id_section = lines[lines.index("Identification Details"):lines.index("Contact Details")] if heading == "Personal Details" else section
            people[heading]["identity_matches"] = id_section[id_section.index("Aadhaar No. :") + 1] == identifier
        return lines[lines.index("Application Type :") + 1], people

    def masked_failure_screenshot(self):
        return self.page.screenshot(full_page=True, mask=[
            self.page.locator("input"), self.page.locator("tbody td:nth-child(4)"),
            self.page.locator(':text-matches("[0-9]{4} ?[0-9]{4} ?[0-9]{4}")'),
        ])
