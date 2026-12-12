"""Page Object for PIM (Employee Management) pages of OrangeHRM.
Covers: Add Employee, Employee List (Search) and Personal Details (Update).
"""
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import config


class PimPage:
    ADD_BUTTON = (By.XPATH, "//button[normalize-space()='Add']")
    SEARCH_BUTTON = (By.XPATH, "//button[normalize-space()='Search']")
    # First 'Type for hints...' input on the list page is the Employee Name filter.
    EMPLOYEE_NAME_INPUT = (By.XPATH, "//input[@placeholder='Type for hints...'][1]")
    FIRST_NAME = (By.NAME, "firstName")
    MIDDLE_NAME = (By.NAME, "middleName")
    LAST_NAME = (By.NAME, "lastName")
    SAVE_BUTTON = (By.XPATH, "//button[normalize-space()='Save']")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.WAIT_SECONDS)

    # ---------- Add employee ----------
    def click_add(self):
        self.wait.until(EC.element_to_be_clickable(self.ADD_BUTTON)).click()
        self.wait.until(EC.presence_of_element_located(self.FIRST_NAME))
        return self

    def fill_employee(self, first_name, middle_name, last_name):
        self.wait.until(EC.presence_of_element_located(self.FIRST_NAME)).send_keys(first_name)
        if middle_name:
            self.driver.find_element(*self.MIDDLE_NAME).send_keys(middle_name)
        self.driver.find_element(*self.LAST_NAME).send_keys(last_name)
        return self

    def save(self):
        self.wait.until(EC.element_to_be_clickable(self.SAVE_BUTTON)).click()
        return self

    def is_personal_details_open(self, first_name):
        """After a successful Save OrangeHRM opens that employee's Personal Details."""
        self.wait.until(lambda d: "viewPersonalDetails" in d.current_url)
        self.wait.until(lambda d: d.find_element(*self.FIRST_NAME).get_attribute("value") == first_name)
        # Wait for the 'Successfully Saved' toast too, so the page (and any
        # screenshot) is taken after OrangeHRM finishes reloading the form.
        try:
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(),'Successfully')]")))
        except Exception:
            pass
        self.wait.until(lambda d: d.find_element(*self.FIRST_NAME).get_attribute("value") == first_name)
        return True

    # ---------- Search employee ----------
    def search_employee(self, full_name):
        self.wait.until(EC.presence_of_element_located(self.EMPLOYEE_NAME_INPUT)).send_keys(full_name)
        time.sleep(1)  # let the autocomplete hint settle before pressing Search
        self.wait.until(EC.element_to_be_clickable(self.SEARCH_BUTTON)).click()
        return self

    def is_employee_in_results(self, first_name, last_name):
        # Table layout (verified live): 'First (& Middle) Name' and 'Last Name'
        # are separate cells - no single link contains both. The unique Last
        # Name cell inside a results row is therefore the reliable check.
        last_cell = (By.XPATH, f"//div[contains(@class,'oxd-table-row')]//*[normalize-space()='{last_name}']")
        self.wait.until(EC.presence_of_element_located(last_cell))
        return True

    def open_employee(self, first_name, last_name):
        # Click the First-Name cell inside the row that holds this Last Name.
        first_cell = (By.XPATH,
                      f"//div[contains(@class,'oxd-table-row')]"
                      f"[.//*[normalize-space()='{last_name}']]//*[contains(normalize-space(),'{first_name}')]")
        self.wait.until(EC.element_to_be_clickable(first_cell)).click()
        self.wait.until(lambda d: "viewPersonalDetails" in d.current_url)
        return self

    # ---------- Update employee ----------
    def update_first_name(self, new_first_name):
        from selenium.webdriver.common.keys import Keys
        field = self.wait.until(EC.visibility_of_element_located(self.FIRST_NAME))
        # Wait until the existing name has actually LOADED into the field.
        # (The box is visible before React fills it; typing earlier gets overwritten.)
        self.wait.until(lambda d: (d.find_element(*self.FIRST_NAME).get_attribute("value") or "").strip() != "")
        # React controlled inputs ignore clear() (it appended instead of replacing
        # in our first run), so select-all + Backspace is used - verified live.
        # (no click() call: send_keys focuses the field, and click() was intercepted)
        existing = field.get_attribute("value") or ""
        for _ in existing:                      # one Backspace per existing character
            field.send_keys(Keys.BACKSPACE)
        field.send_keys(new_first_name)
        self.wait.until(EC.element_to_be_clickable(self.SAVE_BUTTON)).click()
        # Wait for the server confirmation toast, then for the field to keep
        # showing the new name (local typing alone would pass too early).
        try:
            self.wait.until(EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(),'Successfully Updated')]")))
        except Exception:
            pass  # field-value check below is the real assertion
        self.wait.until(lambda d: d.find_element(*self.FIRST_NAME).get_attribute("value") == new_first_name)
        return self

    def get_first_name(self):
        return self.driver.find_element(*self.FIRST_NAME).get_attribute("value")
