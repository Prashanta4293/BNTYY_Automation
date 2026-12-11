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
