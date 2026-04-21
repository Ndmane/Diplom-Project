const express = require('express');
const { Pool } = require('pg');
const path = require('path');

const app = express();
const port = 3000;

// PostgreSQL connection
const pool = new Pool({
    user: 'postgres',      // Replace with your PostgreSQL username
    host: 'localhost',          // Replace with your PostgreSQL host
    database: 'SIS',  // Replace with your PostgreSQL database name
    password: '123qwe',  // Replace with your PostgreSQL password
    port: 5432                 // Default PostgreSQL port; change if different
});

// Middleware
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));
app.use((req, res, next) => {
    res.header('Access-Control-Allow-Origin', '*');
    res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE');
    res.header('Access-Control-Allow-Headers', 'Content-Type');
    next();
});

// Test database connection
pool.connect((err, client, release) => {
    if (err) {
        console.error('Error connecting to PostgreSQL:', err.message);
        return;
    }
    console.log('Connected to PostgreSQL database.');
    release();
});

// Students Endpoints
app.get('/students', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Students');
        console.log('Fetched students:', result.rows);
        res.json(result.rows);
    } catch (err) {
        console.error('Error fetching students:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.get('/students/:id', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Students WHERE student_id = $1', [req.params.id]);
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        res.json(result.rows[0]);
    } catch (err) {
        console.error('Error fetching student:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.post('/students', async (req, res) => {
    const { first_name, last_name, email, dob } = req.body;
    try {
        const result = await pool.query(
            'INSERT INTO Students (first_name, last_name, email, dob) VALUES ($1, $2, $3, $4) RETURNING student_id',
            [first_name, last_name, email, dob]
        );
        res.json({ student_id: result.rows[0].student_id });
    } catch (err) {
        console.error('Error adding student:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.put('/students/:id', async (req, res) => {
    const { first_name, last_name, email, dob } = req.body;
    try {
        const result = await pool.query(
            'UPDATE Students SET first_name = $1, last_name = $2, email = $3, dob = $4 WHERE student_id = $5',
            [first_name, last_name, email, dob, req.params.id]
        );
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        res.json({ message: 'Student updated' });
    } catch (err) {
        console.error('Error updating student:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.delete('/students/:id', async (req, res) => {
    try {
        const result = await pool.query('DELETE FROM Students WHERE student_id = $1', [req.params.id]);
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Student not found' });
        }
        res.json({ message: 'Student deleted' });
    } catch (err) {
        console.error('Error deleting student:', err.message);
        res.status(500).json({ error: err.message });
    }
});

// Courses Endpoints
app.get('/courses', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Courses');
        console.log('Fetched courses:', result.rows);
        res.json(result.rows);
    } catch (err) {
        console.error('Error fetching courses:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.get('/courses/:id', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Courses WHERE course_id = $1', [req.params.id]);
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Course not found' });
        }
        res.json(result.rows[0]);
    } catch (err) {
        console.error('Error fetching course:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.post('/courses', async (req, res) => {
    const { course_name, department_id } = req.body;
    try {
        const result = await pool.query(
            'INSERT INTO Courses (course_name, department_id) VALUES ($1, $2) RETURNING course_id',
            [course_name, department_id]
        );
        res.json({ course_id: result.rows[0].course_id });
    } catch (err) {
        console.error('Error adding course:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.put('/courses/:id', async (req, res) => {
    const { course_name, department_id } = req.body;
    try {
        const result = await pool.query(
            'UPDATE Courses SET course_name = $1, department_id = $2 WHERE course_id = $3',
            [course_name, department_id, req.params.id]
        );
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Course not found' });
        }
        res.json({ message: 'Course updated' });
    } catch (err) {
        console.error('Error updating course:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.delete('/courses/:id', async (req, res) => {
    try {
        const result = await pool.query('DELETE FROM Courses WHERE course_id = $1', [req.params.id]);
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Course not found' });
        }
        res.json({ message: 'Course deleted' });
    } catch (err) {
        console.error('Error deleting course:', err.message);
        res.status(500).json({ error: err.message });
    }
});

// Enrollments Endpoint
app.post('/enrollments', async (req, res) => {
    const { student_id, course_id } = req.body;
    try {
        await pool.query(
            'INSERT INTO Enrollments (student_id, course_id) VALUES ($1, $2)',
            [student_id, course_id]
        );
        res.json({ message: 'Student enrolled' });
    } catch (err) {
        console.error('Error enrolling student:', err.message);
        res.status(500).json({ error: err.message });
    }
});

// Grades Endpoints
app.get('/grades/:courseId', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Grades WHERE course_id = $1', [req.params.courseId]);
        console.log('Fetched grades:', result.rows);
        res.json(result.rows);
    } catch (err) {
        console.error('Error fetching grades:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.get('/grades/single/:id', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Grades WHERE grade_id = $1', [req.params.id]);
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Grade not found' });
        }
        res.json(result.rows[0]);
    } catch (err) {
        console.error('Error fetching grade:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.post('/grades', async (req, res) => {
    const { student_id, course_id, grade } = req.body;
    try {
        const result = await pool.query(
            'INSERT INTO Grades (student_id, course_id, grade) VALUES ($1, $2, $3) RETURNING grade_id',
            [student_id, course_id, grade]
        );
        res.json({ grade_id: result.rows[0].grade_id });
    } catch (err) {
        console.error('Error adding grade:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.put('/grades/:id', async (req, res) => {
    const { grade } = req.body;
    try {
        const result = await pool.query(
            'UPDATE Grades SET grade = $1 WHERE grade_id = $2',
            [grade, req.params.id]
        );
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Grade not found' });
        }
        res.json({ message: 'Grade updated' });
    } catch (err) {
        console.error('Error updating grade:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.delete('/grades/:id', async (req, res) => {
    try {
        const result = await pool.query('DELETE FROM Grades WHERE grade_id = $1', [req.params.id]);
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Grade not found' });
        }
        res.json({ message: 'Grade deleted' });
    } catch (err) {
        console.error('Error deleting grade:', err.message);
        res.status(500).json({ error: err.message });
    }
});

// Attendance Endpoints
app.get('/attendance/:studentId', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Attendance WHERE student_id = $1', [req.params.studentId]);
        console.log('Fetched attendance:', result.rows);
        res.json(result.rows);
    } catch (err) {
        console.error('Error fetching attendance:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.get('/attendance/single/:id', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM Attendance WHERE attendance_id = $1', [req.params.id]);
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Attendance not found' });
        }
        res.json(result.rows[0]);
    } catch (err) {
        console.error('Error fetching attendance:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.post('/attendance', async (req, res) => {
    const { student_id, date, status } = req.body;
    try {
        const result = await pool.query(
            'INSERT INTO Attendance (student_id, date, status) VALUES ($1, $2, $3) RETURNING attendance_id',
            [student_id, date, status]
        );
        res.json({ attendance_id: result.rows[0].attendance_id });
    } catch (err) {
        console.error('Error adding attendance:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.put('/attendance/:id', async (req, res) => {
    const { status } = req.body;
    try {
        const result = await pool.query(
            'UPDATE Attendance SET status = $1 WHERE attendance_id = $2',
            [status, req.params.id]
        );
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Attendance not found' });
        }
        res.json({ message: 'Attendance updated' });
    } catch (err) {
        console.error('Error updating attendance:', err.message);
        res.status(500).json({ error: err.message });
    }
});

app.delete('/attendance/:id', async (req, res) => {
    try {
        const result = await pool.query('DELETE FROM Attendance WHERE attendance_id = $1', [req.params.id]);
        if (result.rowCount === 0) {
            return res.status(404).json({ error: 'Attendance not found' });
        }
        res.json({ message: 'Attendance deleted' });
    } catch (err) {
        console.error('Error deleting attendance:', err.message);
        res.status(500).json({ error: err.message });
    }
});

// Start server
app.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});