"""TC-05: Update employee details.
Steps: login -> PIM -> search employee -> open record -> change First Name
       -> Save
Expected: First Name field shows the updated value after Save.
(Depends on TC-03 creating the employee; TC-04 proves search works first.)
"""
import config
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.pim_page import PimPage
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("TC-05")


def test_tc05_update_employee_details(driver, test_employee):
    full_name = f"{test_employee['first']} {test_employee['last']}"
    log.info("TC-05 started: update employee '%s'", full_name)
    LoginPage(driver).open().login(config.VALID_USERNAME, config.VALID_PASSWORD)
    DashboardPage(driver).is_open()
    DashboardPage(driver).go_to_pim()

    pim = PimPage(driver)
    pim.search_employee(full_name)
    pim.open_employee(test_employee["first"], test_employee["last"])
    pim.update_first_name(test_employee["updated_first"])

    assert pim.get_first_name() == test_employee["updated_first"]
    log.info("First name updated to: %s", pim.get_first_name())
    take_screenshot(driver, "TC05_update_employee")
    log.info("TC-05 PASSED")
