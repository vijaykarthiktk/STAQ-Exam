# STQA Defect Report — OrangeHRM Automation Cycle

| Field | Value |
|---|---|
| Project | OrangeHRM (opensource-demo) — Selenium POM + Cypress + JMeter |
| Test cycle | STQA exam automation run (6 Selenium + 1 Cypress + 3 JMeter scenarios) |
| Application URL | https://opensource-demo.orangehrmlive.com/web/index.php/auth/login |
| Defects logged | 4 (1 automation, 2 product observations, 1 test-environment) |

## Summary by severity

| Severity | Count | IDs |
|---|---|---|
| High | 0 | — |
| Medium | 2 | DEF-01, DEF-04 |
| Low | 2 | DEF-02, DEF-03 |

## Defect details

### DEF-01 — React form ignores `clear()`, updated name appended instead of replaced
- **Type:** Automation defect (found while developing TC-05) · **Severity:** Medium · **Status:** Closed (fixed in framework)
- **Test case:** TC-05 Update employee details
- **Steps:** Open an employee → clear First Name with `field.clear()` → type `STQAUpdated` → Save
- **Expected:** First Name becomes `STQAUpdated`
- **Actual:** `clear()` was a no-op on the React controlled input, value became `STQASTQAUpdated`
  (confirmed by "Successfully Updated" toast after save) and the assertion timed out.
- **Fix:** Wait until existing value loads, delete character-by-character with Backspace keys,
  then type the new name (see `pages/pim_page.py: update_first_name`). TC-05 then passed.
- **Evidence:** `reports/selenium-screenshots/TC05_update_employee.png`

### DEF-02 — Invalid login clears both username and password fields
- **Type:** Product observation · **Severity:** Low · **Priority:** Low · **Status:** Open
- **Test case:** TC-01 Reject login with invalid credentials
- **Steps:** Enter wrong credentials → Login → observe form
- **Expected:** Username retained (common UX practice) so only the password needs correction
- **Actual:** Both fields are cleared; the "Invalid credentials" banner is shown correctly (TC-01 passes)
- **Evidence:** `reports/selenium-screenshots/TC01_invalid_login.png`

### DEF-03 — Personal Details page shows blank loading area after Save
- **Type:** Product observation (UX feedback) · **Severity:** Low · **Priority:** Low · **Status:** Open
- **Test case:** TC-05 Update employee details
- **Steps:** Edit First Name → Save
- **Expected:** Form refreshes immediately with the saved value, or shows a clear progress indicator over the form
- **Actual:** The form area is blank with only a small spinner while data reloads; automated
  read of the field during this window returns empty, which caused flaky reads until a
  "Successfully Updated" toast wait was added.
- **Evidence:** first TC-05 run screenshot (loading spinner, blank Personal Details form)

### DEF-04 — Shared demo server intermittently slow (driver read timeout)
- **Type:** Test-environment risk · **Severity:** Medium · **Status:** Open (mitigated)
- **Test case:** TC-01 (one occurrence during development runs)
- **Steps:** Run Selenium suite against the public demo server
- **Expected:** Pages load within the explicit-wait window (20 s)
- **Actual:** On one run the browser command timed out after 120 s waiting for the
  shared demo server; re-running the same unchanged code passed.
- **Mitigation:** Explicit waits everywhere (20 s), headless Chrome, unique employee
  name per run; final verification run: **6/6 passed**. For a real project use a
  dedicated test environment instead of the shared public demo.

## Exit criteria

- All 6 Selenium scenarios pass on the final run ✔
- Cypress scenario TC-CYP-01 passes ✔
- JMeter scenarios execute with 0% sample errors on LT-01/LT-02 ✔
- No open High/Critical product defects ✔ (DEF-02/DEF-03 are Low, DEF-01 closed)
