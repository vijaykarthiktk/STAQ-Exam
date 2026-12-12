"""TC-04: Search employee by name.
Steps: login -> PIM (list) -> type employee full name -> Search
Expected: the employee appears in the search results table.
(Depends on TC-03, which creates this run's employee - tests run in file order.)
"""
import config
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.pim_page import PimPage
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("TC-04")


def test_tc04_search_employee_by_name(driver, test_employee):
    full_name = f"{test_employee['first']} {test_employee['last']}"
    log.info("TC-04 started: search for '%s'", full_name)
    LoginPage(driver).open().login(config.VALID_USERNAME, config.VALID_PASSWORD)
    DashboardPage(driver).is_open()
    DashboardPage(driver).go_to_pim()

    pim = PimPage(driver)
    pim.search_employee(full_name)

    assert pim.is_employee_in_results(test_employee["first"], test_employee["last"]), \
        "Employee should be listed in search results"
    take_screenshot(driver, "TC04_search_employee")
    log.info("TC-04 PASSED - employee found in results")
