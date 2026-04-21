describe("Machine Learning Page Test", () => {
    it("Should login and load ML section, fill form and submit", () => {
        // Step 1: Login
        cy.visit("/login.html"); // Assuming login.html is served from public directory
        cy.get("#username").type("Admin");
        cy.get("#password").type("5"); // Note: Use a secure password in production
        cy.get("#loginBtn").click();

        // Step 2: Wait for dashboard to load (assuming index.html is the dashboard)
        cy.url().should("include", "index.html");
        // No explicit #ml-link; ML section is default content
        cy.get("#content-area").contains("Loan Approval Inputs").should("be.visible");

        // Step 3: Fill in the form inside #content-area
        cy.get("#content-area").within(() => {
            cy.get("#income").clear().type("50000");
            cy.get("#employment_status").select("Employed"); // Use .select() for <select> element
            cy.get("#credit_score").clear().type("700");
            cy.get("#loan_amount").clear().type("10000");

            cy.get("#make-prediction-btn").click();
        });

        // Step 4: Wait for model result
        cy.get("#content-area").within(() => {
            cy.get("#model-result")
                .should("be.visible")
                .and("not.contain", "Waiting for prediction...")
                .and("contain", "Yes") // Assuming a successful prediction; adjust based on ML model output
                .and("contain", "No"); // Optionally check for either outcome
        });

        // Optional: Verify charts and logs update (if visible)
        cy.get("#toggle-charts-btn").click(); // Show charts
        cy.get("#charts-section").should("not.have.class", "hidden");
        cy.get("#chart").should("exist"); // Check bar chart exists
        cy.get("#scatter-chart").should("exist"); // Check scatter chart exists

        cy.get("#view-prediction-btn").click(); // Show logs
        cy.get("#logs-section").should("not.have.class", "hidden");
        cy.get("#predictionLogsBody tr").should("have.length.greaterThan", 0); // Check logs table has rows
    });
});