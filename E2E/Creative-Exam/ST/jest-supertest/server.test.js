const request = require("supertest");
const bcrypt = require("bcrypt");
const { Pool } = require("pg");
const { app } = require("../src/server.js"); // Adjust path based on your structure


// Mock Kafka to avoid external dependency issues
jest.mock("kafkajs", () => {
    const producerMock = {
        connect: jest.fn().mockResolvedValue(),
        send: jest.fn().mockResolvedValue(),
        disconnect: jest.fn().mockResolvedValue(),
    };
    const consumerMock = {
        connect: jest.fn().mockResolvedValue(),
        subscribe: jest.fn().mockResolvedValue(),
        run: jest.fn().mockResolvedValue(),
    };
    return {
        Kafka: jest.fn().mockImplementation(() => ({
            producer: () => producerMock,
            consumer: () => consumerMock,
        })),
    };
});

const SALT_ROUNDS = 10;

const pool = new Pool({
    user: "postgres",
    host: "localhost",
    database: process.env.DB_NAME || "pagila",
    password: "123qwe",
    port: 5432,
});

// Increase Jest timeout to handle database operations
jest.setTimeout(30000);

let token;

// Setup before all tests
beforeAll(async () => {
    try {
        // Create users table if not exists
        await pool.query(`
            CREATE TABLE IF NOT EXISTS users (
                                                 id SERIAL PRIMARY KEY,
                                                 username VARCHAR(255) NOT NULL UNIQUE,
                password TEXT NOT NULL,
                firstname VARCHAR(255),
                lastname VARCHAR(255),
                role INTEGER
                );
        `);

        // Create logs_pred_loan table if not exists
        await pool.query(`
            CREATE TABLE IF NOT EXISTS logs_pred_loan (
                                                          id SERIAL PRIMARY KEY,
                                                          income NUMERIC,
                                                          employment_status VARCHAR(50),
                credit_score INTEGER,
                loan_amount NUMERIC,
                approved BOOLEAN,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
        `);

        // Create test user
        const hashedPassword = await bcrypt.hash("testpass", SALT_ROUNDS);
        await pool.query("DELETE FROM users WHERE username = 'testuser'");
        await pool.query(
            "INSERT INTO users (username, password, firstname, lastname, role) VALUES ($1, $2, $3, $4, $5)",
            ["testuser", hashedPassword, "Test", "User", 1]
        );

        // Login to get token (optional)
        const res = await request(app).post("/login").send({
            username: "testuser",
            password: "testpass",
        });

        token = res.body.token;
    } catch (err) {
        console.error("beforeAll error:", err);
        throw err;
    }
});

// Cleanup after all tests
afterAll(async () => {
    await pool.query("DELETE FROM users WHERE username = 'testuser'");
    await pool.query("DELETE FROM users WHERE username = 'newuser'");
    await pool.end();
});

// 1. Register a new user
test("POST /register → 200 OK", async () => {
    const res = await request(app).post("/register").send({
        username: "newuser",
        password: "newpass",
        firstname: "New",
        lastname: "User",
        role: 1,
    });
    expect(res.statusCode).toBe(200);
    expect(res.body.message).toBe("User registered successfully!");
});

// 2. Login with valid credentials
test("POST /login → 200 OK", async () => {
    const res = await request(app).post("/login").send({
        username: "testuser",
        password: "testpass",
    });
    expect(res.statusCode).toBe(200);
    expect(res.body.token).toBeDefined();
});

// 3. Login with invalid credentials
test("POST /login → 401 Unauthorized", async () => {
    const res = await request(app).post("/login").send({
        username: "testuser",
        password: "wrongpass",
    });
    expect(res.statusCode).toBe(401);
    expect(res.body.error).toBe("Invalid credentials");
});

// 4. Send valid loan prediction data
test("POST /api/ml-model/send → 201 Created", async () => {
    const res = await request(app).post("/api/ml-model/send").send({
        income: 50000,
        employment_status: "employed",
        credit_score: 700,
        loan_amount: 10000,
    });
    expect(res.statusCode).toBe(201);
    expect(res.body.status).toBe("Sent to Kafka");
});

// 5. Send prediction data with missing fields
test("POST /api/ml-model/send → 400 Bad Request", async () => {
    const res = await request(app).post("/api/ml-model/send").send({
        income: 50000,
        employment_status: "employed",
    });
    expect(res.statusCode).toBe(400);
    expect(res.body.error).toContain("Invalid input: Provide all fields");
});

// 6. Send prediction data with invalid values
test("POST /api/ml-model/send → 400 Bad Request (Invalid Values)", async () => {
    const res = await request(app).post("/api/ml-model/send").send({
        income: -100,
        employment_status: "unemployed",
        credit_score: 200,
        loan_amount: 0,
    });
    expect(res.statusCode).toBe(400);
    expect(res.body.error).toContain("Invalid input: Income");
});

// 7. Get prediction logs
test("GET /api/logs-pred → 200 OK", async () => {
    const res = await request(app).get("/api/logs-pred");
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
});

// 8. Get scatter prediction logs
test("GET /api/logs-pred_scatter → 200 OK", async () => {
    const res = await request(app).get("/api/logs-pred_scatter");
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
});

// 9. Get all predictions
test("GET /api/predictions → 200 OK", async () => {
    const res = await request(app).get("/api/predictions");
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
});

// 10. Get scatter logs data includes expected fields
test("GET /api/logs-pred_scatter → includes fields credit_score, loan_amount, approved", async () => {
    const res = await request(app).get("/api/logs-pred_scatter");
    if (res.body.length > 0) {
        const item = res.body[0];
        expect(item).toHaveProperty("credit_score");
        expect(item).toHaveProperty("loan_amount");
        expect(item).toHaveProperty("approved");
    } else {
        expect(Array.isArray(res.body)).toBe(true);
    }
});


//npx jest --coverage