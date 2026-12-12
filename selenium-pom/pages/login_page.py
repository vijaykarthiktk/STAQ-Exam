"""Page Object for the OrangeHRM Login page.
All locators for this page live here - tests only call simple actions.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import config


class LoginPage:
    USERNAME = (By.NAME, "username")
    PASSWORD = (By.NAME, "password")
    LOGIN_BTN = (By.CSS_SELECTOR, "button[type='submit']")
    # Live DOM check: the banner text is a <p class='oxd-alert-content-text'>
    ERROR_MSG = (By.XPATH, "//p[contains(@class,'oxd-alert-content-text')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.WAIT_SECONDS)

    def open(self):
        self.driver.get(config.BASE_URL)
        self.wait.until(EC.presence_of_element_located(self.USERNAME))
        return self

    def login(self, username, password):
        """Type credentials and click Login (used for valid AND invalid login)."""
        self.wait.until(EC.presence_of_element_located(self.USERNAME)).send_keys(username)
        self.driver.find_element(*self.PASSWORD).send_keys(password)
        self.wait.until(EC.element_to_be_clickable(self.LOGIN_BTN)).click()
        return self

    def get_error_message(self):
        """Wait for and return the 'Invalid credentials' banner text."""
        return self.wait.until(EC.presence_of_element_located(self.ERROR_MSG)).text.strip()

    def is_on_login_page(self):
        # Wait for the form, not just the URL, so screenshots are taken after render.
        self.wait.until(EC.visibility_of_element_located(self.USERNAME))
        return "auth/login" in self.driver.current_url
