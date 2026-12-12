"""One-command runner:  python run_all_tests.py
1) Runs all 6 Selenium tests with pytest (headless Chrome)
2) Prints the console log (also saved to reports/logs/test-run.log)
3) Generates the Extent report at reports/extent-report.html
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utils.extent_report import generate  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    print("=" * 70)
    print("STQA - Selenium POM suite (6 tests) against OrangeHRM demo")
    print("=" * 70)
    result = subprocess.run([sys.executable, "-m", "pytest", "tests", "-v"], cwd=HERE)
    generate()
    print(f"\nReports folder : {HERE.parent / 'reports'}")
    print(f"Extent report  : {HERE.parent / 'reports' / 'extent-report.html'}")
    print(f"Screenshots    : {HERE.parent / 'reports' / 'selenium-screenshots'}")
    print(f"Log file       : {HERE.parent / 'reports' / 'logs' / 'test-run.log'}")
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
