"""TC-06: Logout (added as the 6th critical scenario).
Steps: login -> open user menu -> Logout
Expected: app returns to the login page.
"""
import config
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("TC-06")


def test_tc06_logout(driver):
    log.info("TC-06 started: logout")
    LoginPage(driver).open().login(config.VALID_USERNAME, config.VALID_PASSWORD)
    dashboard = DashboardPage(driver)
    dashboard.is_open()

    dashboard.logout()

    login = LoginPage(driver)
    assert login.is_on_login_page(), "Logout should return to the login page"
    take_screenshot(driver, "TC06_logout")
    log.info("TC-06 PASSED - back on login page: %s", driver.current_url)
