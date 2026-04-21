# ──────────────────────────────────────────────────────────────
# Required Libraries
# ──────────────────────────────────────────────────────────────
import json
import joblib
import numpy as np
from confluent_kafka import Consumer, Producer

# ──────────────────────────────────────────────────────────────
# Constants and Configuration
# ──────────────────────────────────────────────────────────────
BROKER_ADDRESS = 'localhost:9092'
INPUT_TOPIC = 'dss-ml-model-input'
OUTPUT_TOPIC = 'dss-ml-model-output'
OUTPUT_TOPIC_LOGS = 'dss-ml-model-output-logs'
CONSUMER_GROUP_ID = 'iris-group'
MODEL_FILE = 'logistic_model.pkl'
SCALER_FILE = 'scaler.pkl'

# ──────────────────────────────────────────────────────────────
# Load Trained Model and Scaler
# ──────────────────────────────────────────────────────────────
model = joblib.load(MODEL_FILE)
scaler = joblib.load(SCALER_FILE)

# ──────────────────────────────────────────────────────────────
# Kafka Configuration
# ──────────────────────────────────────────────────────────────
conf_consumer = {
    'bootstrap.servers': BROKER_ADDRESS,
    'group.id': CONSUMER_GROUP_ID,
    'auto.offset.reset': 'latest'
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
def send_prediction(result):
    data = json.dumps({ "result": result })
    producer.produce(OUTPUT_TOPIC, value=data.encode('utf-8'))
    producer.flush()

def send_logs(weight, size, temperature, defective):
    data = json.dumps({
        "weight": weight,
        "size": size,
        "temperature": temperature,
        "defective": defective
    })
    producer.produce(OUTPUT_TOPIC_LOGS, value=data.encode('utf-8'))
    producer.flush()

print(" Listening for defect detection...")

# ──────────────────────────────────────────────────────────────
# Main Kafka Polling + ML Prediction Loop
# ──────────────────────────────────────────────────────────────
try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue
        if msg.error():
            print(f" Consumer error: {msg.error()}")
            continue

        try:
            # Parse the input JSON message
            data = json.loads(msg.value().decode('utf-8'))
            weight = float(data.get("weight"))
            size = float(data.get("size"))
            temperature = float(data.get("temperature"))

            # Scale input and make prediction
            input_scaled = scaler.transform([[weight, size, temperature]])
            prediction = int(model.predict(input_scaled)[0])
            label = prediction

            print(f" Received: {weight}, {size}, {temperature} → Predicted: {label}")

            # Send prediction result back
            send_prediction(label)
            send_logs(weight, size, temperature, label)
        except Exception as e:
            print(f" Error processing message: {e}")

except KeyboardInterrupt:
    print(" Shutting down...")

finally:
    consumer.close()


"""
| Feature      | Non-defective Product (0) | Defective Product (1)     |
|--------------|----------------------------|----------------------------|
| Weight       | around 50 ± 5 kg           | around 55 ± 5 kg           |
| Size         | around 20 ± 2 cm           | around 18 ± 2 cm           |
| Temperature  | around 100 ± 10 °C         | around 120 ± 10 °C         |
"""
