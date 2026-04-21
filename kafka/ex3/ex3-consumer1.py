import datetime

from confluent_kafka import Producer, Consumer, KafkaException
import pandas as pd
import json
import time


topic = "para"
kafka_config = {
    'bootstrap.servers': 'localhost:9092',  # Update with actual Kafka broker address
    'group.id': 'employee-consumer-group',
    'auto.offset.reset': 'latest'
}

# Consumer
def process_data(json_string):
    try:
        data = json.loads(json_string)

        required_fields = ["Age", "Gender", "Education", "JoiningYear", "ExperienceInCurrentDomain", "LeaveOrNot", "EverBenched"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
            if not isinstance(data["Age"], int) or not (18 <= data["Age"] <= 65):
                raise ValueError("Invalid age: Must be an integer between 18 and 65")

            data["Education"] = data["Education"].strip().lower()
            data["City"] = data["City"].strip().title()
            data["Gender"] = data["Gender"].strip().capitalize()
            data["EverBenched"] = 1 if data["EverBenched"].strip().lower() == "yes" else 0

            current_year = datetime.now().year
            data["YearsSinceJoining"] = current_year - data["JoiningYear"]

            education_mapping = {"bachelor": 1, "master": 2, "phd": 3}
            data["Education"] = education_mapping.get(data["Education"], 0)

            gender_mapping = {"male": 0, "female": 1}
            data["Gender"] = gender_mapping.get(data["Gender"], -1)

            data["HightRiskEmployee"] = 1 if (
                data["ExperianceInCurrentDomain"] < 2 and data["Age"] < 30 and data["LeaveOrNot"] == 1

            ) else 0

            if data ["ExperienceInCurrentDomain"] > data["YearsSinceJoining"]:
                raise ValueError("Invalid data: Experience exceeds years since joining")

            return json.dumps(data, indent=4)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON format"})
    except ValueError as e:
        return json.dumps({"error": str(e)})




def consume_employee_data():
    consumer = Consumer(kafka_config)
    consumer.subscribe([topic])

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                raise KafkaException(msg.error())

            #print(f"Received: key={msg.key()}, value={msg.value().decode('utf-8')}") #the byte object should be decoded using the UTF-8 encoding (a human-readable string.)
            print(f"Consumed: key={msg.key()}, value={msg.value().decode('utf-8')}")
    except KeyboardInterrupt:
        print("Consumer stopped.")
    finally:
        consumer.close()


if __name__ == "__main__":
    consume_employee_data()
