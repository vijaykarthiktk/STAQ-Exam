"""TC-02: Sign in and open dashboard.
Steps: open login page -> enter Admin/admin123 -> click Login
Expected: Dashboard opens (URL contains /dashboard, 'Dashboard' heading visible).
"""
import config
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("TC-02")


def test_tc02_sign_in_and_open_dashboard(driver):
    log.info("TC-02 started: login with VALID credentials")
    LoginPage(driver).open().login(config.VALID_USERNAME, config.VALID_PASSWORD)

    dashboard = DashboardPage(driver)
    assert dashboard.is_open(), "Dashboard should open after valid login"
    log.info("Dashboard URL: %s", driver.current_url)
    take_screenshot(driver, "TC02_dashboard")
    log.info("TC-02 PASSED")
