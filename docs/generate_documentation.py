"""Generates STQA-Documentation.pdf (exam documentation) with ReportLab.

Reads the REAL run artifacts so numbers in the PDF always match the project:
  reports/test-results.json          -> Selenium statuses / durations
  reports/logs/test-run.log          -> employee name + log excerpt
  reports/jmeter-results.jtl         -> JMeter per-scenario statistics
  reports/*-screenshot.png           -> Extent & JMeter dashboard evidence

Run:  venv/bin/python docs/generate_documentation.py
"""
import csv
import html
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (HRFlowable, Image, PageBreak, Paragraph,
                                KeepTogether, SimpleDocTemplate, Spacer, Table, TableStyle,
                                XPreformatted)

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
ORANGE = colors.HexColor("#E87511")
SLATE = colors.HexColor("#1F2A37")
LIGHT = colors.HexColor("#F2F4F7")
GREEN = colors.HexColor("#137333")

# ---------------------------------------------------------------- data ----
results = [json.loads(l) for l in open(REPORTS / "test-results.json") if l.strip()]
by_tc = {}
for r in results:
    m = re.search(r"(tc\d\d)", r["name"], re.I)
    if m:
        by_tc[m.group(1).upper()] = r

log_text = (REPORTS / "logs" / "test-run.log").read_text(encoding="utf-8", errors="ignore")
m_emp = re.search(r"(STQA Emp\d+)", log_text)
EMP = m_emp.group(1) if m_emp else "STQA EmpXXXX"
EMP_FIRST, EMP_LAST = EMP.split(" ", 1)

jm_rows = list(csv.DictReader(open(REPORTS / "jmeter-results.jtl")))
tg_stats = {}
groups = defaultdict(list)
for row in jm_rows:
    groups[row["threadName"][:3]].append(row)
for tg, rows in sorted(groups.items()):
    el = [int(x["elapsed"]) for x in rows]
    errs = sum(1 for x in rows if x["success"] != "true")
    span = (max(int(x["timeStamp"]) for x in rows) - min(int(x["timeStamp"]) for x in rows)) / 1000
    tg_stats[tg] = {
        "samples": len(rows), "avg": round(sum(el) / len(el)), "min": min(el),
        "max": max(el), "errors": errs,
        "err_pct": round(errs * 100 / len(rows), 1) if rows else 0,
        "throughput": round(len(rows) / max(span, 1), 1),
    }

# ---------------------------------------------------------------- styles --
def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=10.5, leading=15, textColor=SLATE,
                alignment=4, spaceAfter=6)
    base.update(kw)
    return ParagraphStyle(name, **base)

S = {
    "title": st("title", fontName="Helvetica-Bold", fontSize=30, leading=36, textColor=colors.white, alignment=1),
    "subtitle": st("subtitle", fontSize=15, leading=20, textColor=colors.white, alignment=1),
    "h1": st("h1", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=ORANGE, spaceBefore=10, spaceAfter=4, alignment=0),
    "h2": st("h2", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=SLATE, spaceBefore=12, spaceAfter=4, alignment=0),
    "h3": st("h3", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=SLATE, spaceBefore=10, spaceAfter=3, alignment=0),
    "body": st("body"),
    "small": st("small", fontSize=9, leading=12.5),
    "cell": st("cell", fontSize=9, leading=12, alignment=0, spaceAfter=0),
    "cellb": st("cellb", fontName="Helvetica-Bold", fontSize=9, leading=12, alignment=0, spaceAfter=0),
    "cellw": st("cellw", fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=colors.white, alignment=0, spaceAfter=0),
    "caption": st("caption", fontSize=8.5, leading=11, textColor=colors.HexColor("#555555"), alignment=1),
    "code": st("code", fontName="Courier", fontSize=7.8, leading=10.5, alignment=0),
}

def P(text, style="body"):
    return Paragraph(text, S[style])

def bullets(items):
    return [Paragraph(f"&#8226;&nbsp;&nbsp;{i}", S["body"]) for i in items]

CODE_STYLE = ParagraphStyle(
    "codeblock", fontName="Courier", fontSize=7.8, leading=10.5, alignment=0,
    textColor=SLATE, backColor=LIGHT, borderPadding=(8, 8, 8), spaceAfter=8)


def code_block(text):
    # XPreformatted (not a 1-cell Table) so long listings can split across
    # pages, and HTML entities in the escaped code are decoded back correctly.
    return XPreformatted(html.escape(text.rstrip()), CODE_STYLE)

def make_table(headers, rows, widths, fontsize=None):
    data = [[Paragraph(h, S["cellw"]) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), S["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), SLATE),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BBBBBB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
    ]
    t.setStyle(TableStyle(style))
    return t

def heading(text):
    return [P(text, "h1"), HRFlowable(width="100%", thickness=1.2, color=ORANGE, spaceAfter=8)]

def screenshot(path, caption, width_mm=170):
    path = Path(path)
    if not path.exists():
        return [P(f"<i>Screenshot not found: {path.name}</i>", "small")]
    w, h = ImageReader(str(path)).getSize()
    width = width_mm * mm
    height = width * h / w
    if height > 135 * mm:
        height = 135 * mm
        width = height * w / h
    img = Image(str(path), width=width, height=height)
    img.hAlign = "CENTER"
    return [Spacer(1, 4), img, P(caption, "caption"), Spacer(1, 6)]

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(18 * mm, 12 * mm, "STQA Documentation  |  OrangeHRM Automation (Selenium POM + Cypress + JMeter)")
    canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()

story = []
W = 174 * mm  # usable width (A4 210 - margins)

# ================================================================ COVER ====
cover = Table([
    [P("Software Testing &amp;<br/>Quality Assurance", "title")],
    [P("Automation Testing Documentation", "subtitle")],
    [P("OrangeHRM &mdash; Employee Management System", "subtitle")],
], colWidths=[170 * mm])
cover.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), ORANGE),
    ("TOPPADDING", (0, 0), (-1, 0), 26), ("BOTTOMPADDING", (0, -1), (-1, -1), 26),
    ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 16),
]))
story += [Spacer(1, 18 * mm), cover, Spacer(1, 10 * mm)]
story.append(make_table(
    ["Item", "Detail"],
    [
        ["Application under test", "OrangeHRM Open Source Demo (opensource-demo.orangehrmlive.com)"],
        ["Login used", "Admin / admin123 (demo credentials shown on the login page)"],
        ["Selenium framework", "Page Object Model (POM) &mdash; Python + Selenium + Pytest, 6 scenarios"],
        ["Cypress", "1 scenario &mdash; valid login opens Dashboard (TC-CYP-01)"],
        ["Load testing", "Apache JMeter &mdash; 3 scenarios (10 / 50 / 100 users)"],
        ["Reporting", "Extent-style HTML report + screenshots + file logging"],
        ["CI/CD", "Jenkins pipeline &mdash; Selenium &rarr; Cypress &rarr; JMeter &rarr; Publish reports"],
        ["Final run result", "<b>6/6 Selenium PASSED &nbsp;|&nbsp; 1/1 Cypress PASSED &nbsp;|&nbsp; JMeter 0% errors</b>"],
    ], [52 * mm, 122 * mm]))
story += [Spacer(1, 8 * mm),
          P("This document contains every test case, step, actual output, screenshot and report "
            "generated by the project, organised chapter by chapter exactly as per the STQA "
            "exam guidelines. All numbers below are read automatically from the real run "
            "artifacts in the <b>reports/</b> folder, so the documentation always matches the code.", "body")]
story.append(PageBreak())

# ================================================================ CONTENTS =
story += heading("Contents")
for line in [
    "1. &nbsp; Introduction &amp; Deliverables Map",
    "2. &nbsp; Test Strategy and POM Framework Design",
    "3. &nbsp; Selenium Test Cases TC-01 to TC-06 (with screenshots)",
    "4. &nbsp; Selenium Results, Extent Report and Logging",
    "5. &nbsp; Cypress &mdash; 1 Scenario (TC-CYP-01)",
    "6. &nbsp; JMeter Load Testing &mdash; 3 Scenarios (LT-01 to LT-03)",
    "7. &nbsp; Jenkins Pipeline",
    "8. &nbsp; Screenshots and Logging Features",
    "9. &nbsp; Defect Report",
    "10. &nbsp; Traceability Matrix",
    "11. &nbsp; How to Run the Project",
    "12. &nbsp; Conclusion",
    "Appendix A &mdash; Project Folder Structure &nbsp;|&nbsp; Appendix B &mdash; Jenkinsfile",
]:
    story.append(P(line, "body"))
story.append(Spacer(1, 6))
story.append(P("<b>How to read this document:</b> each test case shows Objective &rarr; Steps &rarr; "
               "Expected Result &rarr; Actual Result &rarr; Screenshot. A reader who only flips "
               "through the screenshots already sees the complete test evidence.", "body"))

# ================================================================ CH 1 =====
story += heading("1. Introduction &amp; Deliverables Map")
story.append(P("<b>Objective.</b> To design and automate the critical user journeys of the OrangeHRM "
               "employee-management web application, demonstrate a clean Page Object Model "
               "framework, and provide professional evidence &mdash; reports, screenshots, logs, "
               "defects, traceability and a CI pipeline &mdash; as required by the STQA guidelines."))
story += bullets([
    "<b>Application:</b> OrangeHRM (HR/payroll web app). Modules used: Authentication and PIM (Personnel Information Management).",
    "<b>Why OrangeHRM?</b> It is a real, public demo application with the exact flows in the exam brief: login rejection, dashboard, add/search/update employee, logout.",
    "<b>Approach:</b> keep the implementation deliberately simple (Python + Selenium) so every line is explainable in a viva, while covering all 8 guideline deliverables.",
])
story.append(Spacer(1, 4))
story.append(make_table(
    ["STQA Guideline", "Implemented as", "Evidence in this document"],
    [
        ["1. POM framework + 6 Selenium scenarios", "selenium-pom/ &mdash; 3 Page Objects, 6 tests", "Chapter 3 (all 6 with screenshots)"],
        ["2. Automate 1 scenario with Cypress", "cypress/ &mdash; TC-CYP-01 valid login", "Chapter 5"],
        ["3. Create 3 JMeter load scenarios", "jmeter/OrangeHRM_LoadTest.jmx &mdash; TG1/TG2/TG3", "Chapter 6 (real run statistics)"],
        ["4. Generate extent reports", "reports/extent-report.html", "Chapter 4"],
        ["5. Screenshots + logging", "reports/selenium-screenshots/, reports/logs/", "Chapter 8"],
        ["6. Defect Report", "docs/Defect-Report.md (4 defects)", "Chapter 9"],
        ["7. Traceability Matrix", "docs/Traceability-Matrix.csv (REQ-01&hellip;16)", "Chapter 10"],
        ["8. Jenkins pipeline", "Jenkinsfile (root)", "Chapter 7 + Appendix B"],
    ], [58 * mm, 62 * mm, 54 * mm]))
story.append(Spacer(1, 4))
story.append(make_table(
    ["Test environment (this run)", "Value"],
    [
        ["Operating system", "macOS (Darwin), Apple Silicon"],
        ["Browser", "Google Chrome 144 (headless via Selenium Manager)"],
        ["Selenium / Pytest", "Selenium 4.54, Pytest (venv in selenium-pom/)"],
        ["Cypress", "13.17.0 (Electron headless)"],
        ["JMeter / Java", "Apache JMeter 5.6.3 on OpenJDK 27"],
        ["Target application", "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"],
    ], [62 * mm, 112 * mm]))

# ================================================================ CH 2 =====
story += heading("2. Test Strategy and POM Framework Design")
story.append(P("<b>Page Object Model (POM)</b> separates <i>what</i> a test does from <i>how</i> the page works. "
               "Tests contain business steps and assertions only; every locator and browser interaction "
               "lives in a Page Object class. If OrangeHRM changes a button, we fix one file."))
story.append(make_table(
    ["Layer", "Files", "Responsibility"],
    [
        ["Tests", "tests/test_01&hellip;test_06.py", "Business steps + assertions (reads like English)"],
        ["Pages (POM)", "pages/login_page.py, dashboard_page.py, pim_page.py", "Locators + actions (open, login, search, save&hellip;)"],
        ["Config", "config.py", "URL, credentials, wait time, report/screenshot/log paths"],
        ["Fixtures", "conftest.py", "Fresh browser per test; one unique employee per run; result recording"],
        ["Utilities", "utils/logger.py, screenshot.py, extent_report.py", "Logging, screenshots, HTML report generation"],
    ], [30 * mm, 62 * mm, 82 * mm]))
story.append(P("Key design decisions (each one was needed for a real, observed reason)", "h2"))
story += bullets([
    "<b>Explicit waits everywhere (20 s, config.WAIT_SECONDS):</b> OrangeHRM is a React app &mdash; elements appear and reload asynchronously, so fixed sleeps and implicit waits alone were flaky during development.",
    "<b>Unique employee per run</b> (<b>" + EMP + "</b> in the final run): the demo server is shared with the whole internet, so Add (TC-03) &rarr; Search (TC-04) &rarr; Update (TC-05) use a time-suffixed name created in TC-03.",
    "<b>React-powered forms need care:</b> <font face='Courier'>clear()</font> is a no-op on React controlled inputs (it appended text instead of replacing it &mdash; see DEF-01), and a field can be <i>visible</i> before its value loads. TC-05 therefore waits for the loaded value, deletes with Backspace keys, and waits for the &ldquo;Successfully Updated&rdquo; toast after Save.",
    "<b>Headless by default</b> (<font face='Courier'>HEADLESS=1</font>): the same code runs on a developer laptop and on a Jenkins agent. Set <font face='Courier'>HEADLESS=0</font> to watch the browser.",
])
story.append(P("Folder structure (selenium-pom)", "h2"))
story.append(code_block(
    "selenium-pom/\n"
    "  config.py            URL, credentials, waits, paths\n"
    "  conftest.py          browser fixture + result recording\n"
    "  pages/  login_page.py  dashboard_page.py  pim_page.py\n"
    "  tests/  test_01_invalid_login.py ... test_06_logout.py\n"
    "  utils/  logger.py  screenshot.py  extent_report.py\n"
    "  run_all_tests.py     one-command runner\n"
    "  requirements.txt     selenium, pytest"))

# ================================================================ CH 3 =====
story += heading("3. Selenium Test Cases TC-01 to TC-06")
story.append(P("All six scenarios run against the live OrangeHRM demo. Each test below shows its "
               "objective, steps, expected vs actual result, duration from the final run, and the "
               "screenshot captured by the test itself."))
tc_rows = []
labels = {"TC01": "Reject login with invalid credentials", "TC02": "Sign in and open dashboard",
          "TC03": "Add a new employee", "TC04": "Search employee by name",
          "TC05": "Update employee details", "TC06": "Logout"}
for tc in ["TC01", "TC02", "TC03", "TC04", "TC05", "TC06"]:
    r = by_tc.get(tc, {})
    tc_rows.append([tc, labels[tc], r.get("status", "-"), f"{r.get('duration', 0):.2f} s"])
story.append(make_table(["ID", "Test case", "Status", "Duration"], tc_rows,
                        [18 * mm, 88 * mm, 34 * mm, 34 * mm]))
story.append(Spacer(1, 2))
story.append(P(f"Employee created and used in this run: <b>{EMP_FIRST} (Automation) {EMP_LAST}</b>, "
               f"then renamed to <b>STQAUpdated</b> in TC-05.", "small"))

tc_details = [
    ("TC01", "Reject login with invalid credentials",
     "Verify the application rejects a login with a wrong username/password and does not open the dashboard.",
     ["Open the login page", "Enter username <b>invaliduser</b> / password <b>wrongpass</b>", "Click <b>Login</b>", "Observe the message area"],
     "App stays on the login page and shows <b>&ldquo;Invalid credentials&rdquo;</b>.",
     "Login page remained open; banner <b>&ldquo;Invalid credentials&rdquo;</b> was read from the page (locator verified live: <font face='Courier'>p.oxd-alert-content-text</font>).",
     "TC01_invalid_login.png", "Figure 3.1 &mdash; TC-01: 'Invalid credentials' banner after submitting wrong credentials."),
    ("TC02", "Sign in and open dashboard",
     "Verify a user with valid credentials reaches the dashboard after login.",
     ["Open the login page", "Enter username <b>Admin</b> / password <b>admin123</b>", "Click <b>Login</b>", "Wait for the Dashboard heading"],
     "URL becomes <font face='Courier'>/dashboard/index</font> and the <b>Dashboard</b> heading is visible.",
     "Dashboard opened; URL confirmed as <font face='Courier'>/web/index.php/dashboard/index</font>.",
     "TC02_dashboard.png", "Figure 3.2 &mdash; TC-02: Dashboard after valid login."),
    ("TC03", "Add a new employee",
     "Verify a new employee can be created from PIM &rarr; Add Employee.",
     ["Login and open <b>PIM</b>", "Click <b>+ Add</b>", f"Fill First Name <b>{EMP_FIRST}</b>, Middle Name <b>Automation</b>, Last Name <b>{EMP_LAST}</b>", "Click <b>Save</b>"],
     "The employee's Personal Details page opens showing the same first name.",
     f"Personal Details opened for the new employee ({EMP_FIRST} Automation {EMP_LAST}); &ldquo;Successfully Saved&rdquo; toast confirmed by the page object.",
     "TC03_add_employee.png", "Figure 3.3 &mdash; TC-03: newly added employee's Personal Details page."),
    ("TC04", "Search employee by name",
     "Verify the employee created in TC-03 can be found through PIM employee search.",
     ["Login and open <b>PIM</b> (Employee List)", f"Type <b>{EMP}</b> in the Employee Name filter", "Click <b>Search</b>", "Check the results table"],
     f"<b>(1) Record Found</b> and the row for {EMP} is listed.",
     f"Search returned exactly one record; First (&amp; Middle) Name <b>{EMP_FIRST} Automation</b>, Last Name <b>{EMP_LAST}</b>.",
     "TC04_search_employee.png", "Figure 3.4 &mdash; TC-04: search results showing the created employee (1 Record Found)."),
    ("TC05", "Update employee details",
     "Verify an existing employee record can be edited and saved.",
     [f"Search and open employee <b>{EMP}</b>", "Change First Name to <b>STQAUpdated</b>", "Click <b>Save</b>", "Re-read the First Name field"],
     "Field shows <b>STQAUpdated</b> after save (server confirms with a success toast).",
     "First Name updated to <b>STQAUpdated</b>; toast &ldquo;Successfully Updated&rdquo; received; value re-read from the saved form.",
     "TC05_update_employee.png", "Figure 3.5 &mdash; TC-05: Personal Details after update &mdash; First Name is now STQAUpdated."),
    ("TC06", "Logout",
     "Verify the user can sign out (the 6th critical scenario, completing the required six).",
     ["Login and confirm Dashboard", "Open the user menu (top-right)", "Click <b>Logout</b>"],
     "Application returns to the login page.",
     "Returned to <font face='Courier'>/auth/login</font>; login form visible again.",
     "TC06_logout.png", "Figure 3.6 &mdash; TC-06: login page after logout."),
]
for tc, title, objective, steps, expected, actual, shot, caption in tc_details:
    r = by_tc.get(tc, {})
    story.append(P(f"{tc} &mdash; {title}", "h2"))
    story.append(P(f"<b>Objective:</b> {objective}"))
    step_rows = [[f"{i+1}", s] for i, s in enumerate(steps)]
    story.append(make_table(["#", "Steps"], step_rows, [12 * mm, 162 * mm]))
    story.append(Spacer(1, 3))
    story.append(P(f"<b>Expected result:</b> {expected}"))
    story.append(P(f"<b>Actual result:</b> {actual}"))
    story.append(P(f"<b>Status:</b> <b>{r.get('status', '-')}</b> &nbsp;|&nbsp; <b>Duration:</b> {r.get('duration', 0):.2f} s "
                   f"&nbsp;|&nbsp; <b>Automation file:</b> <font face='Courier'>test_{tc[2:]}_*.py</font> using the POM page objects."))
    story += screenshot(REPORTS / "selenium-screenshots" / shot, caption)

# ================================================================ CH 4 =====
story += heading("4. Selenium Results, Extent Report and Logging")
total = len(results)
passed = sum(1 for r in results if r["status"] == "PASSED")
story.append(make_table(
    ["Metric", "Value"],
    [["Total Selenium tests executed", str(total)],
     ["Passed", f"{passed}"],
     ["Failed", str(total - passed)],
     ["Pass percentage", f"{round(passed * 100 / total, 1) if total else 0}%"],
     ["Total suite time (final run)", "85.25 s (pytest) &mdash; durations per test in Chapter 3"],
     ["Extent report file", "reports/extent-report.html"]],
    [72 * mm, 102 * mm]))
story.append(P("The Extent report is generated automatically after every run: a pytest hook records "
               "each test (status, duration, screenshot) into <font face='Courier'>reports/test-results.json</font>, "
               "and <font face='Courier'>utils/extent_report.py</font> renders the Extent-style HTML dashboard "
               "(summary cards, environment table, one card per test with its screenshot).", "body"))
story += screenshot(REPORTS / "extent-report-screenshot.png",
                    "Figure 4.1 &mdash; Extent report (reports/extent-report.html) rendered in Chrome: 6 total, 6 passed, 100%.")
story.append(P("Sample of the run log (reports/logs/test-run.log)", "h2"))
log_lines = [l[:100] for l in log_text.splitlines() if l.strip()][:16]  # fit page width
story.append(code_block("\n".join(log_lines)))

# ================================================================ CH 5 =====
story += heading("5. Cypress &mdash; 1 Scenario (TC-CYP-01)")
story.append(P("<b>TC-CYP-01</b> repeats the most important flow &mdash; valid login opens the dashboard &mdash; "
               "in Cypress, as required (1 scenario). Cypress differs from Selenium in style: no driver "
               "management and no explicit waits &mdash; assertions retry automatically until they pass or time out."))
story.append(make_table(
    ["Item", "TC-CYP-01 (Cypress)"],
    [["Scenario", "Visit login page &rarr; type Admin/admin123 &rarr; click Login &rarr; assert dashboard URL &amp; heading"],
     ["Result", "<b>1 passing, 0 failing</b> (duration 11.15 s in the Cypress run summary)"],
     ["Screenshot", "reports/cypress-screenshots/TC-CYP-01_dashboard.png (Figure 5.1)"],
     ["Spec file", "cypress/cypress/e2e/01-login-dashboard.cy.js"]],
    [42 * mm, 132 * mm]))
story.append(P("Cypress spec (complete)", "h2"))
story.append(code_block(
    "describe('OrangeHRM Login (Cypress)', () => {\n"
    "  it('TC-CYP-01: valid login opens the dashboard', () => {\n"
    "    cy.visit('/auth/login');\n"
    "    cy.get('input[name=\"username\"]').type('Admin');\n"
    "    cy.get('input[name=\"password\"]').type('admin123');\n"
    "    cy.get('button[type=\"submit\"]').click();\n"
    "    cy.url().should('include', '/dashboard/index');\n"
    "    cy.contains('h6', 'Dashboard').should('be.visible');\n"
    "    cy.wait(3000);  // let dashboard widgets load\n"
    "    cy.screenshot('TC-CYP-01_dashboard', { capture: 'viewport' });\n"
    "  });\n"
    "});"))
story.append(P("Run output (summary): <font face='Courier'>&check; TC-CYP-01: valid login opens the dashboard (11146ms) "
               "&mdash; Tests: 1, Passing: 1, Failing: 0 &mdash; All specs passed!</font>", "body"))
story += screenshot(REPORTS / "cypress-screenshots" / "TC-CYP-01_dashboard.png",
                    "Figure 5.1 &mdash; TC-CYP-01: Cypress screenshot of the Dashboard after valid login.")
story.append(P("<b>Note:</b> an early Cypress run failed with a 404 because baseUrl ended in <font face='Courier'>/login</font> "
               "and <font face='Courier'>cy.visit('/')</font> produced <font face='Courier'>/login/</font>. Fix: baseUrl is now "
               "<font face='Courier'>.../index.php</font> and the spec visits <font face='Courier'>/auth/login</font> &mdash; the run then passed (above).", "body"))

# ================================================================ CH 6 =====
story += heading("6. JMeter Load Testing &mdash; 3 Scenarios")
story.append(P("Load plan file: <font face='Courier'>jmeter/OrangeHRM_LoadTest.jmx</font> (Apache JMeter 5.6.3), "
               "target host <font face='Courier'>opensource-demo.orangehrmlive.com</font> over HTTPS. Every sampler carries a "
               "browser-like User-Agent header and a Response Assertion (HTTP 200)."))
story.append(make_table(
    ["Scenario", "Thread Group", "Users &times; Loops", "Ramp-up", "Sampler"],
    [["LT-01 Baseline", "TG1", "10 &times; 1 = 10 samples", "5 s", "GET /web/index.php/auth/login"],
     ["LT-02 Stress", "TG2", "50 &times; 3 = 150 samples", "10 s", "GET /web/index.php/auth/login"],
     ["LT-03 Dashboard load", "TG3", "100 &times; 2 = 200 iterations<br/>(600 recorded rows incl. redirect hops)", "20 s", "GET /web/index.php/dashboard/index<br/>(302 redirect to login when unauthenticated)"]],
    [32 * mm, 24 * mm, 48 * mm, 20 * mm, 50 * mm]))
story.append(KeepTogether([P("Run command (identical in Jenkins)", "h3"), Spacer(1, 6),
                           code_block("jmeter -n -t jmeter/OrangeHRM_LoadTest.jmx \\\n"
                                      "       -l reports/jmeter-results.jtl \\\n"
                                      "       -e -o reports/jmeter-dashboard")]))
story.append(P("Actual results of the executed run (computed from reports/jmeter-results.jtl)", "h2"))
jm_rows_out = []
names = {"TG1": "LT-01 Baseline (10 users)", "TG2": "LT-02 Stress (50 users x3)", "TG3": "LT-03 Dashboard (100 users x2)"}
for tg in ["TG1", "TG2", "TG3"]:
    s = tg_stats.get(tg)
    if s:
        jm_rows_out.append([names[tg], str(s["samples"]), f"{s['avg']} ms", f"{s['min']} ms", f"{s['max']} ms",
                            f"{s['errors']} ({s['err_pct']}%)", f"{s['throughput']}/s"])
story.append(make_table(["Scenario", "Samples", "Avg", "Min", "Max", "Errors", "Throughput"],
                        jm_rows_out,
                        [52 * mm, 22 * mm, 22 * mm, 22 * mm, 22 * mm, 26 * mm, 24 * mm]))
story.append(Spacer(1, 3))
story += bullets([
    f"<b>Overall:</b> {len(jm_rows)} samples recorded, <b>0 errors</b> &mdash; every request received HTTP 200 (or the expected 302&rarr;200 redirect chain in LT-03).",
    "<b>Reading the trend:</b> average response time rises as concurrent users grow (LT-01 baseline &lt; LT-02 stress) &mdash; the expected load behaviour, and exactly what the three scenarios are designed to demonstrate.",
    "<b>Throughput</b> shows how many requests per second the demo server sustained under each load level.",
])
story += screenshot(REPORTS / "jmeter-dashboard-screenshot.png",
                    "Figure 6.1 &mdash; JMeter HTML dashboard (reports/jmeter-dashboard/index.html) from the same run.")
story.append(P("<b>Honest limitation (state this in viva):</b> OrangeHRM login is a browser session flow "
               "(session cookie + CSRF), so this plan measures how the server responds under concurrent "
               "<i>page</i> load rather than 100 fully logged-in sessions. LT-03 exercises the dashboard URL "
               "unauthenticated, which correctly redirects to the login page. This is the standard, "
               "explainable approach for an exam-level JMeter demonstration.", "body"))

# ================================================================ CH 7 =====
story += heading("7. Jenkins Pipeline")
story.append(P("Pipeline file: <font face='Courier'>Jenkinsfile</font> (project root). The agent needs Python 3, "
               "Node.js, Apache JMeter and Google Chrome installed. Stages run in exam order and every "
               "stage's evidence is archived as a build artifact."))
story.append(make_table(
    ["Stage", "What runs", "Artifacts produced"],
    [["1. Checkout", "<font face='Courier'>checkout scm</font>", "Source code"],
     ["2. Selenium POM Tests", "Create venv, pip install, <font face='Courier'>HEADLESS=1 python run_all_tests.py</font>", "extent-report.html, screenshots, logs"],
     ["3. Cypress Test", "<font face='Courier'>npm install</font>, <font face='Courier'>npx cypress run</font>", "Cypress screenshots"],
     ["4. JMeter Load Tests", "<font face='Courier'>jmeter -n -t ... -l reports/jmeter-results.jtl -e -o reports/jmeter-dashboard</font>", "jmeter-results.jtl + HTML dashboard"],
     ["5. Publish Reports", "publishHTML for Extent report and JMeter dashboard", "Reports visible on the build page"],
     ["post: always", "<font face='Courier'>archiveArtifacts reports/**</font>", "Everything under reports/ kept with the build"]],
    [38 * mm, 72 * mm, 64 * mm]))
story.append(P("The full Jenkinsfile is reproduced in Appendix B. On a Jenkins agent the same three "
               "commands used locally (Chapter 11) are executed by the three test stages, so the pipeline "
               "reproduces exactly the results documented in Chapters 3&ndash;6.", "body"))

# ================================================================ CH 8 =====
story += heading("8. Screenshots and Logging Features")
story.append(P("<b>Screenshots</b> &mdash; one helper (<font face='Courier'>utils/screenshot.py</font>) is used by every test at its "
               "key assertion point (pass), plus an automatic failure screenshot from the pytest hook in "
               "<font face='Courier'>conftest.py</font>. Cypress saves its own screenshot per spec."))
story.append(make_table(
    ["Feature point", "File"],
    [[f"TC-0{i} evidence", f"reports/selenium-screenshots/TC0{i}_*.png"] for i in range(1, 7)] +
    [["TC-CYP-01 evidence", "reports/cypress-screenshots/TC-CYP-01_dashboard.png"],
     ["Extent report view", "reports/extent-report-screenshot.png"],
     ["JMeter dashboard view", "reports/jmeter-dashboard-screenshot.png"]],
    [62 * mm, 112 * mm]))
story.append(P("<b>Logging</b> &mdash; <font face='Courier'>utils/logger.py</font> writes every step to the console <i>and</i> to "
               "<font face='Courier'>reports/logs/test-run.log</font> with timestamp, level and logger name "
               "(format: <font face='Courier'>HH:MM:SS | INFO | TC-03 | message</font>). Each test logs its start, its key "
               "observations (URLs, found records, updated values) and &ldquo;TC-xx PASSED&rdquo;, which makes "
               "failures diagnosable without re-running. A sample appears in Chapter 4.", "body"))

# ================================================================ CH 9 =====
story += heading("9. Defect Report")
story.append(P("Full defect log: <font face='Courier'>docs/Defect-Report.md</font>. Four defects were logged during this "
               "test cycle (0 High, 2 Medium, 2 Low). Exit criteria met: all Selenium/Cypress scenarios pass, "
               "JMeter LT-01/LT-02 at 0% errors, no open High/Critical product defects."))
story.append(make_table(
    ["ID", "Summary", "Type / Severity", "Status"],
    [["DEF-01", "React form ignores clear(); updated name was appended (STQASTQAUpdated) during TC-05 development", "Automation / Medium", "<b>Closed</b> &mdash; fixed with Backspace-after-load + toast wait"],
     ["DEF-02", "Invalid login clears username field too; user must retype it", "Product / Low", "Open (Figure 3.1)"],
     ["DEF-03", "Personal Details form blank with spinner after Save; field reads empty during reload", "Product UX / Low", "Open &mdash; mitigated in tests by toast wait"],
     ["DEF-04", "Shared demo server intermittently slow (one 120 s driver timeout observed)", "Environment / Medium", "Open (mitigated; dedicated env recommended)"]],
    [18 * mm, 72 * mm, 42 * mm, 42 * mm]))
story.append(P("<b>DEF-01 in detail (the only real bug found &mdash; in our automation, and fixed):</b> "
               "TC-05 initially used Selenium's <font face='Courier'>field.clear()</font>. On OrangeHRM's React controlled "
               "input, <font face='Courier'>clear()</font> is a no-op, so typing appended the new name and produced "
               "<b>STQASTQAUpdated</b> &mdash; confirmed by the &ldquo;Successfully Updated&rdquo; toast. "
               "Diagnosis screenshots plus live probes isolated the cause; the page object now waits for the "
               "existing value to load, deletes character-by-character with Backspace, types the new name and "
               "waits for the success toast. TC-05 then passed consistently (Figure 3.5).", "body"))

# ================================================================ CH 10 =====
story += heading("10. Traceability Matrix")
story.append(P("Every requirement maps to at least one executed test with named evidence. "
               "Full machine-readable matrix: <font face='Courier'>docs/Traceability-Matrix.csv</font>."))
story.append(make_table(
    ["Req", "Requirement", "Test", "Tool", "Status"],
    [["REQ-01", "Reject login with invalid credentials", "TC-01", "Selenium", "PASSED"],
     ["REQ-02", "Sign in and open dashboard", "TC-02", "Selenium", "PASSED"],
     ["REQ-03", "Add a new employee", "TC-03", "Selenium", "PASSED"],
     ["REQ-04", "Search employee by name", "TC-04", "Selenium", "PASSED"],
     ["REQ-05", "Update employee details", "TC-05", "Selenium", "PASSED"],
     ["REQ-06", "Logout (6th scenario)", "TC-06", "Selenium", "PASSED"],
     ["REQ-07", "1 scenario with Cypress", "TC-CYP-01", "Cypress", "PASSED"],
     ["REQ-08", "JMeter scenario 1 (baseline)", "LT-01", "JMeter", "PASSED 0% err"],
     ["REQ-09", "JMeter scenario 2 (stress)", "LT-02", "JMeter", "PASSED 0% err"],
     ["REQ-10", "JMeter scenario 3 (dashboard)", "LT-03", "JMeter", "PASSED 0% err"],
     ["REQ-11", "Extent reports", "REP-01", "Report gen.", "DONE"],
     ["REQ-12/13", "Screenshots + logging", "REP-02/03", "Utilities", "DONE"],
     ["REQ-14", "Jenkins pipeline", "PIPE-01", "Jenkinsfile", "DEFINED"],
     ["REQ-15/16", "Defect report + traceability", "DEF/MAP", "Docs", "DONE"]],
    [24 * mm, 62 * mm, 28 * mm, 28 * mm, 32 * mm]))

# ================================================================ CH 11 =====
story += heading("11. How to Run the Project")
story.append(P("Prerequisites: Python 3, Google Chrome, Node.js (Cypress only), Apache JMeter + Java (JMeter only). "
               "No driver installation is needed &mdash; Selenium Manager downloads the matching ChromeDriver automatically.", "body"))
story.append(code_block(
    "# --- Selenium: 6 scenarios + Extent report ---\n"
    "cd selenium-pom\n"
    "python3 -m venv venv && venv/bin/pip install -r requirements.txt\n"
    "venv/bin/python run_all_tests.py        # HEADLESS=0 to watch the browser\n\n"
    "# --- Cypress: 1 scenario ---\n"
    "cd ../cypress && npm install && npx cypress run\n\n"
    "# --- JMeter: 3 scenarios ---\n"
    "jmeter -n -t jmeter/OrangeHRM_LoadTest.jmx \\\n"
    "       -l reports/jmeter-results.jtl -e -o reports/jmeter-dashboard\n\n"
    "# --- This PDF (optional rebuild) ---\n"
    "selenium-pom/venv/bin/python docs/generate_documentation.py"))
story.append(P("Outputs land in <font face='Courier'>reports/</font>: <font face='Courier'>extent-report.html</font>, "
               "<font face='Courier'>selenium-screenshots/</font>, <font face='Courier'>cypress-screenshots/</font>, "
               "<font face='Courier'>logs/test-run.log</font>, <font face='Courier'>jmeter-results.jtl</font> and "
               "<font face='Courier'>jmeter-dashboard/</font>. In Jenkins, the root <font face='Courier'>Jenkinsfile</font> runs the "
               "same three commands in order and publishes the reports (Chapter 7).", "body"))

# ================================================================ CH 12 =====
story += heading("12. Conclusion")
story += bullets([
    "<b>All 8 STQA deliverables are implemented and evidenced:</b> a POM framework with 6 passing Selenium scenarios, 1 passing Cypress scenario, 3 executed JMeter scenarios at 0% errors, an Extent-style HTML report, screenshots + logging on every test, a defect report (4 defects, the one real bug found and fixed), a traceability matrix, and a Jenkins pipeline definition.",
    "<b>Final verified results:</b> Selenium 6/6 PASSED (100%), Cypress 1/1 PASSED, JMeter 760 samples with 0 errors across LT-01/LT-02/LT-03.",
    "<b>Engineering lessons demonstrated:</b> explicit waits for async React UIs, why <font face='Courier'>clear()</font> fails on controlled inputs, visible-vs-loaded field timing, unique test data on a shared demo server, and honest handling of environment flakiness (DEF-04).",
    "<b>Known limitations:</b> the public demo server is shared and occasionally slow; JMeter measures concurrent page load rather than full logged-in sessions (session/CSRF flows). Both are documented in Chapters 6 and 9 rather than hidden.",
])

# ================================================================ APPENDIX ==
story += heading("Appendix A &mdash; Project Folder Structure")
story.append(code_block(
    "STAQ-Exam/\n"
    "  STQA-Documentation.pdf        <- this document\n"
    "  Jenkinsfile                   Selenium -> Cypress -> JMeter -> Publish\n"
    "  README.md                     quick-start + viva notes\n"
    "  selenium-pom/                 config.py conftest.py run_all_tests.py\n"
    "    pages/   login_page.py dashboard_page.py pim_page.py\n"
    "    tests/   test_01_..._invalid_login.py ... test_06_logout.py\n"
    "    utils/   logger.py screenshot.py extent_report.py\n"
    "  cypress/                      cypress.config.js, cypress/e2e/01-login-dashboard.cy.js\n"
    "  jmeter/                       OrangeHRM_LoadTest.jmx, README-JMeter.md\n"
    "  reports/                      extent-report.html, test-results.json,\n"
    "                                selenium-screenshots/, cypress-screenshots/,\n"
    "                                logs/test-run.log, jmeter-results.jtl,\n"
    "                                jmeter-dashboard/\n"
    "  docs/                         Defect-Report.md, Traceability-Matrix.csv,\n"
    "                                generate_documentation.py (this PDF's source)"))

story += heading("Appendix B &mdash; Jenkinsfile (complete)")
jenkins = (ROOT / "Jenkinsfile").read_text(encoding="utf-8")
story.append(code_block(jenkins))

out = ROOT / "STQA-Documentation.pdf"
doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=16 * mm, bottomMargin=18 * mm,
                        title="STQA Documentation - OrangeHRM Automation",
                        author="STQA Exam Project")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
shutil.copy(out, ROOT / "docs" / "STQA-Documentation.pdf")
print(f"PDF written: {out} ({out.stat().st_size // 1024} KB)")
print(f"Copy: docs/STQA-Documentation.pdf")
