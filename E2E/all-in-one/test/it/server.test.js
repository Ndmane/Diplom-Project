// Import supertest for making HTTP requests and the Express app
const request = require("supertest");
const app = require("../../src/server");

// Describe a test suite for the GET / endpoint
describe("GET request for /", () => {
    // Test case: Check if the root endpoint returns the correct response
    it("should return a welcome message", async () => {
        // Make a GET request to the root endpoint. request(app) initialize a test instance of your Express app.
        // This allows you to simulate HTTP requests.
        const response = await request(app).get("/");

        // Assert that the status code is 200 (OK)
        expect(response.statusCode).toBe(200);

        // Assert that the response body matches the expected JSON
        expect(response.body).toEqual({ message: "Hello, world!" });
    });
});

