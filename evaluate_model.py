import json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, average_precision_score
)

# Load
model  = joblib.load("model/fraud_model.pkl")
scaler = joblib.load("model/scaler.pkl")

with open("model/config.json") as f:
    THRESHOLD = json.load(f)["threshold"]

# Prepare same way as training
df = pd.read_csv("data/creditcard.csv")
df["Amount"] = scaler.transform(df[["Amount"]])
df = df.drop(columns=["Time"])

X = df.drop("Class", axis=1)
y = df["Class"]

_, X_test, _, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# Predict
probs = model.predict_proba(X_test)[:, 1]
preds = (probs >= THRESHOLD).astype(int)

# Results
print(f"\n{'='*45}")
print(f"  Threshold used       : {THRESHOLD:.2f}")
print(f"{'='*45}")
print(f"\n  ROC-AUC Score        : {roc_auc_score(y_test, probs):.4f}")
print(f"  Avg Precision Score  : {average_precision_score(y_test, probs):.4f}")

print(f"\n{classification_report(y_test, preds, target_names=['Legit','Fraud'])}")

cm = confusion_matrix(y_test, preds)
tn, fp, fn, tp = cm.ravel()

print(f"{'='*45}")
print(f"  Confusion Matrix")
print(f"{'='*45}")
print(f"  True  Negatives  (legit  correct) : {tn}")
print(f"  False Positives  (legit  as fraud): {fp}")
print(f"  False Negatives  (fraud  missed)  : {fn}")
print(f"  True  Positives  (fraud  correct) : {tp}")
print(f"{'='*45}")
print(f"  Fraud Recall     : {tp/(tp+fn)*100:.1f}%  (frauds caught)")
print(f"  Fraud Precision  : {tp/(tp+fp)*100:.1f}%  (flagged = real fraud)")
print(f"  False Alarm Rate : {fp/(fp+tn)*100:.2f}% (legit blocked)")
print(f"{'='*45}\n")