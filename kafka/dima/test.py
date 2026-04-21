from confluent_kafka import Consumer, Producer
import json
import time

# Kafka settings
KAFKA_BROKER = "localhost:9092"

# Topics
PAYMENT_STREAM_TOPIC = "dss-payment-stream"
CUSTOMER_STREAM_TOPIC = "dss-customer-stream"

VALIDATED_PAYMENT_TOPIC = "dss-payment-validated"
VALIDATED_CUSTOMER_TOPIC = "dss-customer-validated"
HIGH_VALUE_TOPIC = "high-value-transactions"

# Kafka Producer
producer = Producer({'bootstrap.servers': KAFKA_BROKER})

def send_to_topic(data, topic):
    producer.produce(topic, key=str(data.get("customer_id", "no_id")), value=json.dumps(data))
    producer.flush()


def process_customer(data):
    data['first_name'] = data['first_name'].upper()
    data['last_name'] = data['last_name'].upper()
    data['email'] = data['email'].lower()
    return data

def process_payment(data):
    """Business logic for payments"""
    data["amount"] = float(data["amount"])
    if data["amount"] < 2:
        data["amount_category"] = 1
    elif data["amount"] <= 5:
        data["amount_category"] = 2
    else:
        data["amount_category"] = 3

    active_mapping = {"true": 1, "false": 0, True: 1, False: 0}
    data["active"] = active_mapping.get(str(data.get("activebool")).lower(), 0)
    if "activebool" in data:
        del data["activebool"]

    print(data)
    return data

# Consumer setup
consumer_conf = {
    'bootstrap.servers': KAFKA_BROKER,
    'group.id': 'product-processor',
    'auto.offset.reset': 'earliest'
}
consumer = Consumer(consumer_conf)
consumer.subscribe([PAYMENT_STREAM_TOPIC, CUSTOMER_STREAM_TOPIC])

print("Kafka Consumer started and listening...")

while True:
    msg = consumer.poll(1.0)
    if msg is None:
        continue
    if msg.error():
        print(f"Consumer error: {msg.error()}")
        continue

    topic = msg.topic()
    data = json.loads(msg.value().decode('utf-8'))
    print(f"Received from {topic}: {data}")

    if topic == PAYMENT_STREAM_TOPIC:
        validated = process_payment(data)
        send_to_topic(validated, VALIDATED_PAYMENT_TOPIC)
        print(f"Sent to {VALIDATED_PAYMENT_TOPIC}")

        if validated["amount"] > 8:
            send_to_topic(validated, HIGH_VALUE_TOPIC)
            print(f"High-value → Sent to {HIGH_VALUE_TOPIC}")

    elif topic == CUSTOMER_STREAM_TOPIC:
        validated = process_customer(data)
        send_to_topic(validated, VALIDATED_CUSTOMER_TOPIC)
        print(f"Sent to {VALIDATED_CUSTOMER_TOPIC}")

consumer.close()
