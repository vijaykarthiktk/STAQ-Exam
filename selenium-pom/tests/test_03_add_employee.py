"""TC-03: Add a new employee.
Steps: login -> PIM -> Add -> fill First/Middle/Last name -> Save
Expected: Employee's Personal Details page opens with the same first name.
"""
import config
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.pim_page import PimPage
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("TC-03")


def test_tc03_add_new_employee(driver, test_employee):
    log.info("TC-03 started: add employee %s %s", test_employee["first"], test_employee["last"])
    LoginPage(driver).open().login(config.VALID_USERNAME, config.VALID_PASSWORD)
    DashboardPage(driver).is_open()
    DashboardPage(driver).go_to_pim()

    pim = PimPage(driver)
    pim.click_add()
    pim.fill_employee(test_employee["first"], test_employee["middle"], test_employee["last"])
    pim.save()

    assert pim.is_personal_details_open(test_employee["first"]), \
        "Personal Details page should open with the new employee"
    log.info("New employee created. URL: %s", driver.current_url)
    take_screenshot(driver, "TC03_add_employee")
    log.info("TC-03 PASSED")
