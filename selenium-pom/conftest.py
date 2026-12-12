"""Pytest fixtures + result recording.

- `driver`          : a fresh Chrome browser for every test (isolated runs)
- `test_employee`   : one unique employee name per run, shared by TC-03/04/05
- pytest hooks      : write reports/test-results.json (+ screenshot on failure)
                      which utils/extent_report.py turns into the HTML report.
"""
import json
import time
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

import config
from utils.logger import get_logger
from utils.screenshot import take_screenshot

log = get_logger("Conftest")


@pytest.fixture()
def driver():
    options = Options()
    if config.HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1400,1100")
    options.add_argument("--disable-gpu")
    d = webdriver.Chrome(options=options)   # Selenium Manager finds the driver itself
    d.implicitly_wait(5)
    log.info("Browser launched (headless=%s)", config.HEADLESS)
    yield d
    d.quit()
    log.info("Browser closed")


@pytest.fixture(scope="session")
def test_employee():
    """Unique per run (e.g. STQA / Emp120815) so Add -> Search -> Update chain works
    on the shared demo server, even on repeated runs."""
    suffix = time.strftime("%d%H%M")
    return {"first": "STQA", "middle": "Automation", "last": f"Emp{suffix}",
            "updated_first": "STQAUpdated"}


# ---------------- result recording for the Extent report ----------------
def pytest_sessionstart(session):
    Path(config.RESULTS_FILE).parent.mkdir(parents=True, exist_ok=True)
    Path(config.RESULTS_FILE).write_text("", encoding="utf-8")   # fresh file per run


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    record = {
        "name": item.name,
        "status": "PASSED" if report.passed else "FAILED",
        "duration": round(report.duration, 2),
        "time": datetime.now().strftime("%H:%M:%S"),
        "screenshot": "",
        "error": "",
    }
    if report.failed:
        record["error"] = str(report.longrepr)[:600]
        driver = item.funcargs.get("driver") if hasattr(item, "funcargs") else None
        if driver is not None:
            try:
                path = take_screenshot(driver, f"FAIL_{item.name}")
                record["screenshot"] = f"selenium-screenshots/{path.name}"
            except Exception as exc:            # never mask the real failure
                log.warning("Failure screenshot failed: %s", exc)
    else:
        # Attach the screenshot the test itself saved (TC01_..., TC02_..., ...)
        tc_id = str(item.name).split("_")[1].upper() if "_" in item.name else ""
        shots = sorted(Path(config.SCREENSHOT_DIR).glob(f"{tc_id}*.png"),
                       key=lambda p: p.stat().st_mtime) if tc_id else []
        if shots:
            record["screenshot"] = f"selenium-screenshots/{shots[-1].name}"
    with open(config.RESULTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
