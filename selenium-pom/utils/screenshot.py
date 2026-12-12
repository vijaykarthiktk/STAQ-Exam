"""Screenshot helper - one method used by every test (pass and fail)."""
from pathlib import Path

import config
from utils.logger import get_logger

log = get_logger("Screenshot")


def take_screenshot(driver, name):
    """Save <name>.png into reports/selenium-screenshots/ and return its path."""
    path = Path(config.SCREENSHOT_DIR) / f"{name}.png"
    driver.save_screenshot(str(path))
    log.info(f"Screenshot saved: {path.name}")
    return path
