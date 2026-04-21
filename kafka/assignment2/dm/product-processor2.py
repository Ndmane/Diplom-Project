from confluent_kafka import Consumer, Producer
import json
import time


KAFKA_BROKER = "localhost:9092"
PRODUCTS_TOPIC = "dss-payment-stream"
VALIDATED_TOPIC = "high-value-transactions"


# Kafka Producer for sending validated products
def send_validated_product(data):
    producer = Producer({'bootstrap.servers': KAFKA_BROKER})
    producer.produce(VALIDATED_TOPIC, key=str(data['customer_id']), value=json.dumps(data))
    producer.flush()

# Process product
def process_product(data):
    """Business logic: Validate and adjust price."""
    # payment_mapping = {"cash": 0, "card": 1, "unknown": -1}
    # if isinstance(data.get("payment_type"), str):
    #     if data["payment_type"] not in payment_mapping:
    #         data["payment_type"] = "unknown"
    #
    #     data["payment_type"] = payment_mapping.get(data["payment_type"], -1)
    data["amount"] = float(data["amount"])

    if data["amount"] < 2:
        data["amount_category"] = 1
    elif data["amount"] <= 5:
        data["amount_category"] = 2
    elif data["amount"] > 5:
        data["amount_category"] = 3

    #active_mapping = {True: 1, False: 0}  # changing activebool type
    #data["activebool"] = active_mapping.get(data["activebool"])
    active_mapping = {"true": 1, "false": 0, True: 1, False: 0}
    data["activebool"] = active_mapping.get(str(data.get("activebool")).lower())

    return data


# Kafka Consumer for receiving products to process
# Kafka Consumer Configuration
consumer_conf = {
    'bootstrap.servers': KAFKA_BROKER,
    'group.id': 'product-processor',
    'auto.offset.reset': 'earliest'
}
consumer = Consumer(consumer_conf)
consumer.subscribe([PRODUCTS_TOPIC])

print("Python Kafka Consumer listening...")

# Processing Loop
while True:
    msg = consumer.poll(1.0)
    if msg is None:
        continue
    if msg.error():
        print(f"Consumer error: {msg.error()}")
        continue

    data = json.loads(msg.value().decode('utf-8'))
    print(f"Received: {data}")
    # print(data["price"])
    # Apply business logic
    # Process product
    validated_product = process_product(data)
    print(f"Processed: {validated_product}")
    time.sleep(0.5)

    if validated_product["amount"] > 8:
        send_validated_product(validated_product)

consumer.close()
