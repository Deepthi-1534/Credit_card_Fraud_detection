from kafka import KafkaConsumer
import json, time
import pandas as pd
import joblib
from pymongo import MongoClient
from collections import defaultdict
from utils.mitre_mapping import map_to_mitre

# Load model
model = joblib.load("model/fraud_model.pkl")
scaler = joblib.load("model/scaler.pkl")

# Load threshold
with open("model/threshold_config.json") as f:
    THRESHOLD = json.load(f)["threshold"]

# MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["fraud_db"]

# Kafka
consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

print(" Consumer started...")

# Window
window_data = defaultdict(list)
WINDOW_SIZE = 300
MIN_EVENTS = 5

# Metrics
total = 0
fraud_count = 0

def detect_threat_type(data, prob, ip_events):
    """Determine threat type from transaction context for better MITRE mapping."""
    amount = data.get("Amount", 0)
    event_count = len(ip_events)

    if event_count >= MIN_EVENTS:
        return "rapid_txn"          # card testing / burst pattern
    elif amount > 1000:
        return "high_amount"        # large financial theft
    elif data.get("Source IP", "").startswith("192.168"):
        return "account_takeover"   # internal/suspicious IP
    else:
        return "fraud"              # generic fallback

for message in consumer:
    data = message.value
    df = pd.DataFrame([data])

    # Drop columns XGBoost can't handle
    drop_cols = [c for c in ["Class", "Time", "Source IP"] if c in df.columns]
    df = df.drop(columns=drop_cols)

    # Drop any remaining object/string columns safely
    df = df.select_dtypes(include=["int64", "float64", "bool", "category"])

    df["Amount"] = scaler.transform(df[["Amount"]])
    prob = model.predict_proba(df)[0][1]

    total += 1
    current_time = time.time()
    ip = data.get("Source IP", "unknown")

    if prob >= THRESHOLD:
        fraud_count += 1

        threat_type = detect_threat_type(data, prob, window_data[ip])
        mitre = map_to_mitre(threat_type)

        record = {
            **data,
            "fraud_prob": float(prob),
            "timestamp": current_time,
            "threat_type": threat_type,
            "mitre": mitre
        }

        db.fraud.insert_one(record)
        window_data[ip].append(record)

        print(f" Fraud: {ip} | prob={prob:.2f} | {mitre['technique_id']} - {mitre['technique_name']}")

    # WINDOW AGGREGATION
    for ip, events in list(window_data.items()):
        window_data[ip] = [e for e in events if current_time - e["timestamp"] <= WINDOW_SIZE]

        if len(window_data[ip]) >= MIN_EVENTS:
            confidence = sum(e["fraud_prob"] for e in window_data[ip]) / len(window_data[ip])

            threat_type = "rapid_txn"
            mitre = map_to_mitre(threat_type)

            campaign = {
                "attacker_ip": ip,
                "event_count": len(window_data[ip]),
                "confidence_score": round(confidence, 3),
                "threat_type": threat_type,
                "mitre": mitre,
                "timestamp": current_time
            }

            db.campaigns.insert_one(campaign)

            print(f" Campaign: {ip} | events={len(window_data[ip])} | {mitre['tactic_name']}")

            window_data[ip] = []

    if total % 1000 == 0:
        print(f"Processed: {total} | Fraud %: {(fraud_count/total)*100:.2f}%")