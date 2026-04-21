describe("Login Test", () => {
  beforeEach(() => {
    cy.clearLocalStorage();
    cy.visit("/login.html");
  });

  it("Should log in with valid credentials and redirect based on role - for admin", () => {
    cy.get("#username").type("admin0");
    cy.get("#password").type("0");
    cy.get("#loginBtn").click();
    cy.url().should("include", "dashboard.html");
    cy.get("#userinfo").should("contain", "Officer Friendly");
  });

});