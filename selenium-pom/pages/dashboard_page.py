"""Page Object for the OrangeHRM Dashboard (home page after login)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import config


class DashboardPage:
    HEADING = (By.XPATH, "//h6[normalize-space()='Dashboard']")
    PIM_MENU = (By.XPATH, "//span[normalize-space()='PIM']")
    USER_MENU = (By.XPATH, "//p[contains(@class,'userdropdown-name')]")
    LOGOUT_LINK = (By.XPATH, "//a[normalize-space()='Logout']")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.WAIT_SECONDS)

    def is_open(self):
        """True when the Dashboard heading is visible and URL is /dashboard."""
        self.wait.until(EC.visibility_of_element_located(self.HEADING))
        return "dashboard" in self.driver.current_url.lower()

    def go_to_pim(self):
        """Main reason this page exists in POM terms: one method = one navigation task."""
        self.wait.until(EC.element_to_be_clickable(self.PIM_MENU)).click()
        self.wait.until(lambda d: "pim" in d.current_url.lower())
        return self

    def logout(self):
        self.wait.until(EC.element_to_be_clickable(self.USER_MENU)).click()
        self.wait.until(EC.element_to_be_clickable(self.LOGOUT_LINK)).click()
        self.wait.until(lambda d: "auth/login" in d.current_url)
        return self
