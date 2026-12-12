const { defineConfig } = require('cypress');

// STQA guideline: automate 1 scenario with Cypress.
// Base URL is the OrangeHRM demo login page, so specs use short paths.
module.exports = defineConfig({
  e2e: {
    baseUrl: 'https://opensource-demo.orangehrmlive.com/web/index.php',
    screenshotOnRunFailure: true,
    defaultCommandTimeout: 20000,
    pageLoadTimeout: 60000,
  },
});
