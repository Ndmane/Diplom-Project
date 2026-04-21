from kafka import KafkaProducer
import json
import time
import pandas as pd

# Настройка Kafka продюсера
producer = KafkaProducer(bootstrap_servers="localhost:9092",
                         value_serializer=lambda v: json.dumps(v).encode('utf-8'))

# Чтение JSON-файла построчно и отправка в Kafka
with open("merged_payments_customers.json", "r", encoding="utf-8") as file:
    data_list = json.load(file)  # Читаем весь JSON как массив
    for data in data_list:
        producer.send("dss-payment-stream", data)
        time.sleep(0.5)


print("Producer has sent all messages.")
producer.close()