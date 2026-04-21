const express = require("express");
const bodyParser = require("body-parser");
const { Kafka } = require("kafkajs");
const path = require("path");
const { Pool } = require('pg');
const jwt = require("jsonwebtoken");
const bcrypt = require("bcrypt");
const http = require("http");
const socketIo = require("socket.io");

const app = express();
const server = http.createServer(app);
const io = socketIo(server);

const PORT = 3000;
const SECRET_KEY = "my-secret-key-is-this-at-least-256-bits"; // Must match client-side
const SALT_ROUNDS = 10;

app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, 'public')));

// PostgreSQL connection
const pool = new Pool({
    user: 'postgres',
    host: 'localhost',
    database: 'pagila',
    password: '123qwe',
    port: 5432,
});

// Kafka configuration
const kafka = new Kafka({
    clientId: "job-application-service",
    brokers: ["localhost:9092"]
});

const producer = kafka.producer();
const predconsumer = kafka.consumer({ groupId: "job-application-group" });

// Create database table for job application predictions
const initializeTables = async () => {
    try {
        await pool.query(`
CREATE TABLE IF NOT EXISTS logs_pred_job_application (
    id SERIAL PRIMARY KEY,
    degree VARCHAR(50),
    experience_years FLOAT,
    skill_match FLOAT,
    will_get_interview BOOLEAN,
    timestamp VARCHAR(50)
)
`);
        console.log("Job application prediction table initialized");
    } catch (err) {
        console.error("Error creating table:", err);
    }
};
initializeTables();

// Socket.IO connection handling
io.on('connection', (socket) => {
    console.log('A user connected:', socket.id);
    socket.on('disconnect', () => {
        console.log('User disconnected:', socket.id);
    });
});

// API to send job application data for prediction
app.post("/api/ml-model/send", async (req, res) => {
    const { degree, experience_years, skill_match } = req.body;

    // Validate input
    if (!degree || experience_years === undefined || skill_match === undefined) {
        return res.status(400).json({ error: "Missing required fields: degree, experience_years, skill_match" });
    }

    const degreeLower = degree.toLowerCase();
    const validDegrees = ['none', 'bachelor', 'bachelors', 'bachelor\'s', 'master', 'masters', 'master\'s', 'phd', 'doctorate'];
    if (!validDegrees.includes(degreeLower)) {
        return res.status(400).json({ error: "Invalid degree. Must be one of: none, bachelor, master, phd" });
    }

    if (experience_years < 0 || experience_years > 30) {
        return res.status(400).json({ error: "Invalid experience_years. Must be between 0 and 30" });
    }

    if (skill_match < 0 || skill_match > 100) {
        return res.status(400).json({ error: "Invalid skill_match. Must be between 0 and 100" });
    }

    const message = { degree, experience_years, skill_match };

    try {
        await producer.connect();
        await producer.send({
            topic: "job-application-input",
            messages: [{ key: Date.now().toString(), value: JSON.stringify(message) }]
        });
        await producer.disconnect();
        res.status(201).json({ status: "Sent to Kafka", ...message });
    } catch (err) {
        console.error("Kafka send failed:", err.message);
        res.status(500).json({ error: "Kafka send failed", details: err.message });
    }
});

// Kafka consumer to listen for prediction results and logs
const startKafkaPredictionListener = async () => {
    await predconsumer.connect();
    await predconsumer.subscribe({ topic: "job-application-output", fromBeginning: true });
    await predconsumer.subscribe({ topic: "job-application-output-logs", fromBeginning: true });

    await predconsumer.run({
        eachMessage: async ({ topic, message }) => {
            if (topic === "job-application-output") {
                try {
                    const modelResult = JSON.parse(message.value.toString());
                    console.log("Received ML output from Kafka:", modelResult);
                    io.emit('model-result', modelResult); // Emit to connected clients
                } catch (err) {
                    console.error("Error parsing Kafka output message:", err.message);
                }
            } else if (topic === "job-application-output-logs") {
                try {
                    const log_result = JSON.parse(message.value.toString());
                    await pool.query(
                        `INSERT INTO logs_pred_job_application (degree, experience_years, skill_match, will_get_interview, timestamp)
VALUES ($1, $2, $3, $4, $5)`,
                        [log_result.degree, log_result.experience_years, log_result.skill_match, log_result.will_get_interview, log_result.timestamp]
                    );
                    console.log("Logged prediction to database:", log_result);
                } catch (err) {
                    console.error("Error processing Kafka log message:", err.message);
                }
            }
        }
    });
};
startKafkaPredictionListener().catch(console.error);

// API to get prediction statistics (e.g., count of Yes/No interviews)
app.get('/api/logs-pred', async (req, res) => {
    try {
        const result = await pool.query(
            'SELECT will_get_interview, COUNT(*) AS counts_f FROM logs_pred_job_application GROUP BY will_get_interview ORDER BY counts_f DESC'
        );
        res.json(result.rows);
    } catch (error) {
        res.status(500).json({ error: 'Database error' });
    }
});

// API to get scatter plot data for visualization
app.get('/api/logs-pred_scatter', async (req, res) => {
    try {
        const result = await pool.query(
            'SELECT experience_years, skill_match, will_get_interview FROM logs_pred_job_application'
        );
        res.json(result.rows);
    } catch (error) {
        res.status(500).json({ error: 'Database error' });
    }
});

// API to get all prediction logs
app.get('/api/predictions', async (req, res) => {
    try {
        const result = await pool.query(
            'SELECT degree, experience_years, skill_match, will_get_interview, timestamp FROM logs_pred_job_application'
        );
        res.json(result.rows);
    } catch (error) {
        res.status(500).json({ error: 'Database error' });
    }
});

// Middleware to authenticate JWT tokens
const authenticateToken = (req, res, next) => {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith("Bearer ")) {
        console.error("Missing or invalid Authorization header:", authHeader);
        return res.status(401).json({ error: "Unauthorized: Missing or invalid token" });
    }
    const token = authHeader.split(" ")[1];
    try {
        const decoded = jwt.verify(token, SECRET_KEY);
        req.decodedToken = decoded;
        console.log("Token verified successfully for user:", decoded.username);
        next();
    } catch (error) {
        console.error("Token verification error:", error.message);
        return res.status(403).json({ error: "Forbidden: Invalid token" });
    }
};

// User registration
app.post("/register", async (req, res) => {
    const { username, password, firstname, lastname, role } = req.body;
    try {
        const hashedPassword = await bcrypt.hash(password, SALT_ROUNDS);
        await pool.query(
            "INSERT INTO users (username, password, firstname, lastname, role) VALUES ($1, $2, $3, $4, $5)",
            [username, hashedPassword, firstname, lastname, role]
        );
        res.json({ message: "User registered successfully!" });
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// User login
app.post("/login", async (req, res) => {
    const { username, password } = req.body;
    try {
        const result = await pool.query("SELECT * FROM users WHERE username = $1", [username]);
        const user = result.rows[0];
        if (!user || !(await bcrypt.compare(password, user.password))) {
            return res.status(401).json({ error: "Invalid credentials" });
        }
        const token = jwt.sign(
            { id: user.id, username: user.username, firstname: user.firstname, lastname: user.lastname, role: user.role },
            SECRET_KEY,
            { expiresIn: "30d" }
        );
        res.json({ token });
    } catch (err) {
        res.status(500).json({ error: "Server error" });
    }
});

// Start the server
server.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
    });
