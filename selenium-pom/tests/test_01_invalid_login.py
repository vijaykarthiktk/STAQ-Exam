"""TC-01: Reject login with invalid credentials.
Steps: open login page -> enter wrong username/password -> click Login
Expected: app stays on login page and shows 'Invalid credentials'.
"""
import config
from pages.login_page import LoginPage
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("TC-01")


def test_tc01_reject_login_with_invalid_credentials(driver):
    log.info("TC-01 started: login with INVALID credentials")
    login = LoginPage(driver).open()
    login.login(config.INVALID_USERNAME, config.INVALID_PASSWORD)

    assert login.is_on_login_page(), "User should remain on the login page"

    error = login.get_error_message()
    log.info("Error message shown: '%s'", error)
    take_screenshot(driver, "TC01_invalid_login")
    assert "Invalid credentials" in error
    log.info("TC-01 PASSED")
