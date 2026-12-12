# Cypress — 1 scenario (STQA guideline #2)

**Scenario TC-CYP-01:** Sign in with valid credentials (`Admin` / `admin123`)
and verify the Dashboard opens. Screenshots are saved automatically.

## Run

```bash
cd cypress
npm install          # one time: installs Cypress
npx cypress run      # headless run (same command Jenkins uses)
# or
npx cypress open     # interactive runner (watch it run)
```

## Files

| File | Purpose |
|---|---|
| `cypress.config.js` | baseUrl + timeouts |
| `cypress/e2e/01-login-dashboard.cy.js` | the single scenario |
| `cypress/support/e2e.js` | support file (kept empty on purpose) |
| `cypress/screenshots/` | screenshot evidence after a run |

Key difference from Selenium: Cypress automatically retries assertions
(`cy.contains(...).should('be.visible')` waits until it passes), so there
is no explicit `WebDriverWait` code.
