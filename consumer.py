from confluent_kafka import Consumer
consumer = Consumer({
       'bootstrap.servers': 'localhost:9092',
       'group.id': 'anupama-group',
       'auto.offset.reset': 'earliest'
   })
consumer.subscribe(['test'])

try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print(f'Error: {msg.error()}')
            continue
        print(f'Got: key={msg.key()} value={msg.value()} partition={msg.partition()} offset={msg.offset()}')
except KeyboardInterrupt:
    pass
finally:
    consumer.close()