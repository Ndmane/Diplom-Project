describe("Loan Approval Prediction Test", () => {
    beforeEach(() => {
        cy.clearLocalStorage();
        cy.visit("/login.html");
        cy.get("#username").type("admin0");
        cy.get("#password").type("0");
        cy.get("#loginBtn").click();
        cy.url().should("include", "dashboard.html");
        cy.get("a[href='predictor.html']").first().click();
        cy.url().should("include", "predictor.html");
    });

    it("Should submit loan prediction and display result", () => {
        cy.intercept("POST", "/api/ml-model/send").as("sendPrediction");
        cy.get("#income").type("50000");
        cy.get("#employment_status").select("Employed");
        cy.get("#credit_score").type("700");
        cy.get("#loan_amount").type("10000");
        cy.get("#make-prediction-btn").click();
        cy.wait("@sendPrediction").its("response.statusCode").should("eq", 201);

    });

    it("Should toggle charts visibility", () => {
        cy.intercept("GET", "/api/logs-pred?type=loan").as("getLogs");
        cy.intercept("GET", "/api/logs-pred_scatter?type=loan").as("getScatter");
        cy.get("#toggle-charts-btn").click();
        cy.wait(["@getLogs", "@getScatter"]);
        cy.get("#charts-section").should("not.have.class", "hidden");

        cy.get("#toggle-charts-btn").click();
        cy.get("#charts-section").should("have.class", "hidden");
    });
});