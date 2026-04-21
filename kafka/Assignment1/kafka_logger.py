from kafka import KafkaConsumer
import json
import csv
from datetime import datetime

# Настройка Kafka потребителя для логирования
consumer: KafkaConsumer = KafkaConsumer("dss-payment-stream",
                         bootstrap_servers='localhost:9092',
                         auto_offset_reset='earliest',
                         value_deserializer=lambda v: json.loads(v.decode('utf-8')))

# Открываем файл в режиме добавления новых записей
with open("logg.csv", "a", newline="") as file:
    writer = csv.writer(file)
    for message in consumer:
        record = message.value
        writer.writerow([datetime.now(), record])  # Запись данных с временной меткой

print("Logging complete.")