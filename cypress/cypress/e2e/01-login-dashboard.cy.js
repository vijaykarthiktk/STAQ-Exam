/// <reference types="cypress" />
//
// TC-CYP-01 (Cypress, 1 scenario as per STQA guidelines):
//   Sign in with valid credentials and verify the Dashboard opens.
// Same business flow as Selenium TC-02, written in Cypress style:
// no explicit waits needed - Cypress retries assertions automatically.

describe('OrangeHRM Login (Cypress)', () => {
  it('TC-CYP-01: valid login opens the dashboard', () => {
    // Arrange + Act
    cy.visit('/auth/login');
    cy.get('input[name="username"]').type('Admin');
    cy.get('input[name="password"]').type('admin123');
    cy.get('button[type="submit"]').click();

    // Assert: URL changed to dashboard and heading is visible
    cy.url().should('include', '/dashboard/index');
    cy.contains('h6', 'Dashboard').should('be.visible');

    // Let the dashboard widgets finish loading, then screenshot the viewport
    // (a full-page capture looks messy - the dashboard page is very tall).
    cy.wait(3000);
    cy.screenshot('TC-CYP-01_dashboard', { capture: 'viewport' });
  });
});
