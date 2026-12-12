"""Central configuration for the Selenium POM framework.
Change the URL / credentials here only - tests never hard-code them.
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent          # STAQ-Exam/
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOT_DIR = REPORTS_DIR / "selenium-screenshots"
LOG_DIR = REPORTS_DIR / "logs"
RESULTS_FILE = REPORTS_DIR / "test-results.json"
EXTENT_REPORT = REPORTS_DIR / "extent-report.html"

BASE_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
VALID_USERNAME = "Admin"
VALID_PASSWORD = "admin123"
INVALID_USERNAME = "invaliduser"
INVALID_PASSWORD = "wrongpass"

# Headless by default (works in Jenkins). Set HEADLESS=0 to watch the browser.
HEADLESS = os.getenv("HEADLESS", "1") == "1"
WAIT_SECONDS = 20          # one place controls every explicit wait

for folder in (SCREENSHOT_DIR, LOG_DIR):
    folder.mkdir(parents=True, exist_ok=True)
