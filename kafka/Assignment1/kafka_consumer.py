from kafka import KafkaConsumer
import json

# Настройка Kafka потребителя
consumer = KafkaConsumer("dss-payment-stream",
                         bootstrap_servers='localhost:9092',
                         group_id="consumer-group-1",
                         auto_offset_reset='earliest',
                         value_deserializer=lambda v: json.loads(v.decode('utf-8')))

print("Consumer is listening to the stream...")

# Чтение и обработка сообщений
for message in consumer:
    record = message.value
    print("Received:", record)

for message in consumer:
    record = message.value

    # Очистка данных: замена пустых значений на "unknown"
    record['payment_type'] = record.get('payment_type', 'unknown')
    if record['payment_type'] == "":
        record['payment_type'] = "unknown"

    # Пропуск записей с отрицательной суммой
    if record['amount'] < 0:
        continue

        # Преобразование категориальных данных в числовые значения
    payment_type_mapping = {"cash": 0, "card": 1, "unknown": -1}
    record['payment_type'] = payment_type_mapping.get(record['payment_type'].lower(), -1)

    # Конвертация значения "customer_active" в числовой формат
    record['customer_active'] = 1 if record.get('customer_active', "false").lower() == "true" else 0

    # Классификация сумм платежей по категориям
    if record['amount'] < 2:
        record['amount_category'] = 1  # small
    elif 2 <= record['amount'] <= 5:
        record['amount_category'] = 2  # medium
    else:
        record['amount_category'] = 3  # large

    # Проверка высоких платежей
    if record['amount'] > 8:
        print("High-value transaction:", record)

    print("Processed record:", record)

consumer.close()