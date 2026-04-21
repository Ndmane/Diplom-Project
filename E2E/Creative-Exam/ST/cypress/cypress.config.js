const { defineConfig } = require("cypress");

module.exports = defineConfig({
  projectId: '5w5zjf',
  e2e: {
    baseUrl: "http://localhost:3000",
    supportFile: false,// Set your application's base URL
    setupNodeEvents(on, config) {
      // implement node event listeners here
    },
  },
});