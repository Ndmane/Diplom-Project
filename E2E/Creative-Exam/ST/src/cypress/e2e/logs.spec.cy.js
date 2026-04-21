describe("Logs Viewer and Scatter Plot Page Test", () => {
    it("Should login and display scatter plot and logs", () => {
        // Step 1: Login
        cy.visit("/login.html");
        cy.get("#username").type("Admin");
        cy.get("#password").type("5");
        cy.get("#loginBtn").click();

        // Step 2: Wait for dashboard and go to logs page
        cy.url().should("include", "index.html");

        cy.get("#logs-link").click();

        cy.contains("Scatter Plot: Temp vs Humidity").should("be.visible");

        cy.get("#scatter").should("exist").and("be.visible");

        cy.get("#log-list").should("exist");

        cy.get("#log-list").find("tr").should("have.length.greaterThan", 0);
    });
});