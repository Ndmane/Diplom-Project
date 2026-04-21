import json
import numpy as np
import joblib
from confluent_kafka import Consumer, KafkaException, KafkaError, Producer

# ───────────────────────────────────────────────────────────────
# Configuration
# ───────────────────────────────────────────────────────────────
KAFKA_BROKER = 'localhost:9092'  # Kafka broker address
INPUT_TOPIC = 'dss-ml-house-price-model-input'  # Input topic for receiving data
OUTPUT_TOPIC = 'dss-ml-house-price-model-output'  # Output topic for sending predictions
GROUP_ID = 'house-price-consumer-group'  # Kafka consumer group ID
MODEL_PATH = 'linear_house_model.pkl'  # Path to the saved model file

# ───────────────────────────────────────────────────────────────
# Load ML Model
# ───────────────────────────────────────────────────────────────
model = joblib.load(MODEL_PATH)  # Load the trained model from file
print("House Price Predictor is ready.")

# ───────────────────────────────────────────────────────────────
# Kafka Consumer Configuration
# ───────────────────────────────────────────────────────────────
consumer_conf = {
    'bootstrap.servers': KAFKA_BROKER,  # Kafka broker address
    'group.id': GROUP_ID,  # Consumer group ID
    'auto.offset.reset': 'latest'  # Start reading from the latest message
}
consumer = Consumer(consumer_conf)  # Create a Kafka consumer
consumer.subscribe([INPUT_TOPIC])  # Subscribe to the input topic

# ───────────────────────────────────────────────────────────────
# Kafka Producer Configuration
# ───────────────────────────────────────────────────────────────
producer_conf = {
    'bootstrap.servers': KAFKA_BROKER  # Kafka broker address for the producer
}
producer = Producer(producer_conf)  # Create a Kafka producer

# ───────────────────────────────────────────────────────────────
# Delivery Callback for Producer
# ───────────────────────────────────────────────────────────────
def delivery_report(err, msg):
    """
    This callback function will be called after a message is sent to Kafka.
    It logs the result of the delivery attempt.
    """
    if err is not None:
        print(f"Delivery failed: {err}")
    else:
        print(f"Prediction sent to {msg.topic()} [partition {msg.partition()}] at offset {msg.offset()}")

# ───────────────────────────────────────────────────────────────
# Main Processing Loop
# ───────────────────────────────────────────────────────────────
try:
    while True:
        msg = consumer.poll(timeout=1.0)  # Poll Kafka for messages with a 1-second timeout

        if msg is None:
            continue  # No new message, keep waiting
        elif msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:  # End of partition reached
                print(f"End of partition at {msg.partition()} offset {msg.offset()}")
            else:
                raise KafkaException(msg.error())  # Raise error if it's not EOF
        else:
            try:
                # Parse JSON input message
                message_value = msg.value().decode('utf-8')  # Decode the message from bytes to string
                message_json = json.loads(message_value)  # Convert JSON string to a Python dictionary

                print("Received message: " + json.dumps(message_json))  # Log received message

                # Extract features from the message (area in square meters and number of bedrooms)
                sqft = message_json['sqft']
                bedrooms = message_json['bedrooms']

                # Prepare the input data for prediction
                user_input = np.array([[sqft, bedrooms]])

                # Predict the price using the trained model
                predicted_price = model.predict(user_input)[0]

                # Output the prediction
                print(f"Predicted house price: {predicted_price:,.2f}")

                # Create JSON result with predicted price
                result_json = json.dumps({
                    "sqft": sqft,
                    "bedrooms": bedrooms,
                    "predicted_price": round(predicted_price, 2)  # Round the predicted price to 2 decimal places
                })

                # Send the prediction result to the output Kafka topic
                producer.produce(
                    topic=OUTPUT_TOPIC,
                    value=result_json,
                    callback=delivery_report  # Callback function for delivery confirmation
                )
                producer.flush()  # Ensure the message is sent to Kafka

            except Exception as e:
                print(f"Error processing message: {e}\n")  # Log error if something goes wrong

except KeyboardInterrupt:
    # ──────────────────────────────────────────────────────────────
    # Gracefully handle keyboard interrupt (Ctrl+C)
    # ──────────────────────────────────────────────────────────────
    print("Exiting...")

finally:
    # ──────────────────────────────────────────────────────────────
    # Close the Kafka consumer to clean up resources
    # ──────────────────────────────────────────────────────────────
    consumer.close()

# ───────────────────────────────────────────────────────────────────
# Expected Message Format from Kafka (example):
# { "sqft": 2200, "bedrooms": 3 }
# ───────────────────────────────────────────────────────────────────

