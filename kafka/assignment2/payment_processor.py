from confluent_kafka import Consumer, Producer
import json

KAFKA_BROKER = 'localhost:9092'
PAYMENT_TOPIC = 'dss-payment-stream'
HIGH_VALUE_TOPIC = 'high-value-transactions'

def send_high_value_transaction(transaction):
    try:
        producer = Producer({'bootstrap.servers': KAFKA_BROKER})
        producer.produce(HIGH_VALUE_TOPIC, key=str(transaction['payment_id']), value=json.dumps(transaction))
        producer.flush()
        print(f'Python Consumer: Sent to high-value-transactions: {transaction}')
    except Exception as e:
        print(f'Python Consumer: Error sending to high-value-transactions: {e}')

def process_payment(payment):
    print(f'Python Consumer: Processing payment: {payment}')
    try:
        # Ensure amount is a float
        payment['amount'] = float(payment['amount'])
        if payment['amount'] < 0:
            print('Python Consumer: Discarding: Negative amount')
            return None
        payment['payment_type'] = payment.get('payment_type', 'unknown') or 'unknown'

        # Categorization
        payment_type_map = {'cash': 0, 'card': 1, 'unknown': -1}
        payment['payment_type_code'] = payment_type_map.get(payment['payment_type'], -1)
        payment['customer_active'] = 1 if payment.get('active', False) else 0
        payment['amount_category'] = 1 if payment['amount'] < 2 else 2 if payment['amount'] <= 5 else 3

        # High-value check
        if payment['amount'] > 8:
            print('Python Consumer: High-value transaction detected')
            return payment
        print('Python Consumer: Not a high-value transaction')
        return None
    except (ValueError, KeyError) as e:
        print(f'Python Consumer: Error processing payment: {e}')
        return None

consumer_conf = {
    'bootstrap.servers': KAFKA_BROKER,
    'group.id': 'payment-processor',
    'auto.offset.reset': 'earliest',
    'enable.auto.commit': True,
}
consumer = Consumer(consumer_conf)

try:
    consumer.subscribe([PAYMENT_TOPIC])
    print(f'Python Consumer: Successfully subscribed to {PAYMENT_TOPIC}')
except Exception as e:
    print(f'Python Consumer: Error subscribing to {PAYMENT_TOPIC}: {e}')

print('Python Kafka Consumer listening...')

while True:
    try:
        msg = consumer.poll(1.0)
        if msg is None:
            print('Python Consumer: No message received')
            continue
        if msg.error():
            print(f'Python Consumer: Consumer error: {msg.error()}')
            continue

        payment = json.loads(msg.value().decode('utf-8'))
        print(f'Python Consumer: Received: {payment}')

        processed_payment = process_payment(payment)
        if processed_payment:
            print(f'Python Consumer: High-value transaction: {processed_payment}')
            send_high_value_transaction(processed_payment)
        else:
            print('Python Consumer: Processed but not high-value')
    except Exception as e:
        print(f'Python Consumer: Error in consumer loop: {e}')