# ──────────────────────────────────────────────────────────────
# Required Libraries
# ──────────────────────────────────────────────────────────────
import json
import joblib
import numpy as np
from confluent_kafka import Consumer, Producer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import time

# ──────────────────────────────────────────────────────────────
# Constants and Configuration
# ──────────────────────────────────────────────────────────────
BROKER_ADDRESS = 'localhost:9092'
INPUT_TOPIC = 'job-application-input'
OUTPUT_TOPIC = 'job-application-output'
OUTPUT_TOPIC_LOGS = 'job-application-output-logs'
CONSUMER_GROUP_ID = 'job-application-python-group'
MODEL_FILE = 'job_application_model.pkl'
SCALER_FILE = 'job_application_scaler.pkl'

# ──────────────────────────────────────────────────────────────
# Generate Synthetic Dataset for Job Application Success
# ──────────────────────────────────────────────────────────────
def generate_dataset(n_samples=1000):
    np.random.seed(42)
    # Degree: 0=None, 1=Bachelor’s, 2=Master’s, 3=PhD
    degree = np.random.choice([0, 1, 2, 3], n_samples, p=[0.1, 0.5, 0.3, 0.1])
    # Experience Years: Normal distribution around 5 ± 3 years, clipped 0–30
    experience_years = np.clip(np.random.normal(5, 3, n_samples), 0, 30)
    # Skill Match %: Uniform distribution between 0–100%
    skill_match = np.random.uniform(0, 100, n_samples)

    X = np.column_stack((degree, experience_years, skill_match))
    # Interview likelihood: Higher degree, more experience, and higher skill match increase chances
    y = ((degree >= 1) & (experience_years > 2) & (skill_match > 70)).astype(int)
    # Add some noise to make it more realistic
    noise = np.random.choice([0, 1], n_samples, p=[0.9, 0.1])
    y = np.logical_xor(y, noise).astype(int)
    return X, y

# ──────────────────────────────────────────────────────────────
# Train Logistic Regression Model
# ──────────────────────────────────────────────────────────────
def train_model():
    X, y = generate_dataset()
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    model = LogisticRegression(random_state=42)
    model.fit(X_train_scaled, y_train)

    joblib.dump(model, MODEL_FILE)
    joblib.dump(scaler, SCALER_FILE)
    print(f"Model saved as {MODEL_FILE} and scaler as {SCALER_FILE}")
    return model, scaler

# ──────────────────────────────────────────────────────────────
# Load Trained Model and Scaler
# ──────────────────────────────────────────────────────────────
try:
    model = joblib.load(MODEL_FILE)
    scaler = joblib.load(SCALER_FILE)
except (OSError, FileNotFoundError):
    print("Model or scaler files not found. Training new model...")
    model, scaler = train_model()

# ──────────────────────────────────────────────────────────────
# Kafka Configuration
# ──────────────────────────────────────────────────────────────
conf_consumer = {
    'bootstrap.servers': BROKER_ADDRESS,
    'group.id': CONSUMER_GROUP_ID,
    'auto.offset.reset': 'earliest'
}

conf_producer = {
    'bootstrap.servers': BROKER_ADDRESS
}

# ──────────────────────────────────────────────────────────────
# Initialize Kafka Consumer and Producer
# ──────────────────────────────────────────────────────────────
consumer = Consumer(conf_consumer)
producer = Producer(conf_producer)

# Subscribe to the input topic
consumer.subscribe([INPUT_TOPIC])

# ──────────────────────────────────────────────────────────────
# Function to Send Prediction to Output Topic
# ──────────────────────────────────────────────────────────────
def send_prediction(interview):
    data = json.dumps({"will_get_interview": bool(interview)})
    producer.produce(OUTPUT_TOPIC, value=data.encode('utf-8'))
    producer.flush()

def send_logs(degree, experience_years, skill_match, interview):
    data = json.dumps({
        "degree": degree,
        "experience_years": experience_years,
        "skill_match": skill_match,
        "will_get_interview": bool(interview),
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())
    })
    producer.produce(OUTPUT_TOPIC_LOGS, value=data.encode('utf-8'))
    producer.flush()

print("Listening for job application predictions...")

# ──────────────────────────────────────────────────────────────
# Main Kafka Polling + ML Prediction Loop
# ──────────────────────────────────────────────────────────────
try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue
        if msg.error():
            print(f"Consumer error: {msg.error()}")
            continue

        try:
            # Parse the input JSON message
            data = json.loads(msg.value().decode('utf-8'))
            print(f"Received message: {data}")

            # Check for required fields
            required_fields = ["degree", "experience_years", "skill_match"]
            if not all(field in data for field in required_fields):
                print(f"Skipping message: Missing required fields {required_fields}")
                continue

            # Extract and validate fields
            degree = data.get("degree")
            experience_years = data.get("experience_years")
            skill_match = data.get("skill_match")

            # Convert to float and validate
            try:
                experience_years = float(experience_years)
                skill_match = float(skill_match)
            except (TypeError, ValueError) as e:
                raise ValueError(f"Invalid numeric value: {e}")

            # Validate degree and map to numeric
            degree_lower = degree.lower()
            degree_map = {
                'none': 0,
                'bachelor': 1, 'bachelors': 1, 'bachelor\'s': 1,
                'master': 2, 'masters': 2, 'master\'s': 2,
                'phd': 3, 'doctorate': 3
            }
            if degree_lower not in degree_map:
                raise ValueError(f"Invalid degree: {degree}. Must be one of: none, bachelor, master, phd")
            degree_num = degree_map[degree_lower]

            # Input validation
            if experience_years < 0 or experience_years > 30:
                raise ValueError(f"Invalid experience years: {experience_years}. Must be between 0 and 30.")
            if skill_match < 0 or skill_match > 100:
                raise ValueError(f"Invalid skill match: {skill_match}. Must be between 0 and 100.")

            # Scale input and make prediction
            input_scaled = scaler.transform([[degree_num, experience_years, skill_match]])
            prediction = model.predict(input_scaled)[0]
            interview = int(prediction)
            label = "Yes" if interview else "No"

            print(f"Received: {degree}, {experience_years} years, {skill_match}% skill match → Predicted: {label}")

            # Send prediction result back
            send_prediction(interview)
            send_logs(degree, experience_years, skill_match, interview)
        except ValueError as ve:
            print(f"Validation error: {ve}")
        except Exception as e:
            print(f"Error processing message: {e}")

except KeyboardInterrupt:
    print("Shutting down...")

finally:
    consumer.close()

"""
| Feature           | No Interview (0)             | Yes Interview (1)          |
|-------------------|------------------------------|----------------------------|
| Degree            | Often None (0)               | Bachelor’s or higher (1–3) |
| Experience Years  | Often < 2 years              | Typically > 2 years        |
| Skill Match %     | Often ≤ 70%                  | Typically > 70%            |
"""
