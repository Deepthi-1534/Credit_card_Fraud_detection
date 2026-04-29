from kafka import KafkaProducer
import pandas as pd, json, time
import random

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

df = pd.read_csv("data/creditcard.csv")

#  ADD THIS FUNCTION
def generate_ip():
    return f"192.168.1.{random.randint(1,50)}"

print(" Producer started...")

for i, row in df.iterrows():
    record = row.to_dict()

    
    record["Source IP"] = generate_ip()

    producer.send("transactions", record)

    #  OPTIONAL (for visibility)
    if i % 1000 == 0:
        print(f"Sent {i} records")

    time.sleep(0.001)

producer.flush()
print(" Streaming done")