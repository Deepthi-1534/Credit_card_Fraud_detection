from fastapi import FastAPI
from pymongo import MongoClient

app = FastAPI()

client = MongoClient("mongodb://localhost:27017/")
db = client["fraud_db"]

@app.get("/fraud")
def get_fraud():
    return list(db.fraud.find({}, {"_id": 0}).limit(100))

@app.get("/campaigns")
def get_campaigns():
    return list(db.campaigns.find({}, {"_id": 0}).limit(100))