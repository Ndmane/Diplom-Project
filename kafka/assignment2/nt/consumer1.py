from confluent_kafka import Consumer, KafkaError
import json
from confluent_kafka import Producer

conf = {
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'payment-group',
    'auto.offset.reset': 'earliest'
}

consumer = Consumer(conf)
producer = Producer({'bootstrap.servers': 'localhost:9092'})

consumer.subscribe(['dss-payment-stream'])


def process_payment(data):
    # Cleaning
    if data.get('amount', 0) < 0:
        return None
    data['payment_type'] = data.get('payment_type', 'unknown') or 'unknown'

    # Categorization
    data['payment_type_code'] = {'cash': 0, 'card': 1, 'unknown': -1}.get(data['payment_type'], -1)
    data['customer_active_code'] = 1 if data.get('active', False) else 0
    amount = float(data.get('amount', 0))
    if amount < 2:
        data['amount_category'] = 1  # small
    elif amount <= 5:
        data['amount_category'] = 2  # medium
    else:
        data['amount_category'] = 3  # large

    # High-value transaction
    if amount > 8:
        high_value_data = {
            'payment_id': data['payment_id'],
            'customer_id': data['customer_id'],
            'amount': data['amount']
        }
        producer.produce('high-value-transactions', json.dumps(high_value_data))
        producer.flush()

    return data


while True:
    msg = consumer.poll(1.0)
    if msg is None:
        continue
    if msg.error():
        print(f"Consumer error: {msg.error()}")
        continue

    data = json.loads(msg.value().decode('utf-8'))
    processed = process_payment(data)
    if processed:
        print(f"Consumer 1 processed: {processed}")