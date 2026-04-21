from confluent_kafka.admin import AdminClient, NewTopic

# Kafka broker configuration
BROKER_ADDRESS = 'localhost:9092'

# List of topics to create
TOPICS = [
    'job-application-input',
    'job-application-output',
    'job-application-output-logs'
]

# Create AdminClient
admin_client = AdminClient({'bootstrap.servers': BROKER_ADDRESS})

# Define topic configurations
new_topics = [
    NewTopic(topic, num_partitions=1, replication_factor=1)
    for topic in TOPICS
]

# Create topics
fs = admin_client.create_topics(new_topics)

# Wait for each topic creation to complete
for topic, f in fs.items():
    try:
        f.result()  # The result() method blocks until the topic is created or fails
        print(f"Topic {topic} created successfully")
    except Exception as e:
        print(f"Failed to create topic {topic}: {e}")

# Optional: List all topics to verify
existing_topics = admin_client.list_topics().topics
print("\nExisting topics:")
for topic in existing_topics:
    print(topic)