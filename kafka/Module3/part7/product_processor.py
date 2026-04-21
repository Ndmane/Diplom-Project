from confluent_kafka import Consumer, Producer
import json

KAFKA_BROKER = "localhost:9092"
PRODUCTS_TOPIC = "dss-products"
VALIDATED_TOPIC = "dss-validated-products"


# Kafka Producer for sending validated products
def send_validated_product(product):
    producer = Producer({'bootstrap.servers': KAFKA_BROKER})
    producer.produce(VALIDATED_TOPIC, key=str(product['id']), value=json.dumps(product))
    producer.flush()

# Process product
def process_product(product):
    """Business logic: Validate and adjust price."""
    price = product["price"]

    # Example rules
    if price < 500:
        price *= 0.9  # Apply 10% discount
    price *= 1.05  # Add 5% tax

    product["price"] = round(price, 2)
    return product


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

    product = json.loads(msg.value().decode('utf-8'))
    print(f"Received: {product}")

    # Apply business logic
    # Process product
    validated_product = process_product(product)
    print(f"Processed: {validated_product}")

    send_validated_product(validated_product)

consumer.close()
