from confluent_kafka import Producer

def delivery_report(err, msg):
    if err is not None:
        print(f'Delivery failed: {err}')
    else:
        print(f'Delivered to {msg.topic()} partition {msg.partition()} offset {msg.offset()}')

producer = Producer({'bootstrap.servers': 'localhost:9092'})

messages = [
    ('user1', 'a'), ('user2', 'b'), ('user3', 'c'), ('user4', 'd'), ('user5', 'e'),
    ('user6', 'f'), ('user7', 'g'), ('user8', 'h'), ('user9', 'i'), ('user10', 'j'),
]

for key, value in messages:
    producer.produce('test', key=key, value=value, callback=delivery_report)

producer.flush()