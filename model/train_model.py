import os, json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import precision_recall_fscore_support
from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE

df = pd.read_csv("data/creditcard.csv")

scaler = StandardScaler()
df['Amount'] = scaler.fit_transform(df[['Amount']])
df = df.drop(columns=['Time'])

X = df.drop("Class", axis=1)
y = df["Class"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# SMOTE
X_train, y_train = SMOTE().fit_resample(X_train, y_train)

scale = (y == 0).sum() / (y == 1).sum()
model = XGBClassifier(scale_pos_weight=scale)
model.fit(X_train, y_train)

probs = model.predict_proba(X_test)[:,1]

best_t = 0.5
for t in np.arange(0.3, 0.9, 0.01):
    preds = (probs >= t).astype(int)
    p,r,f1,_ = precision_recall_fscore_support(y_test, preds, average='binary')
    if p > 0.95:
        best_t = t
        break

os.makedirs("model", exist_ok=True)
joblib.dump(model, "model/fraud_model.pkl")
joblib.dump(scaler, "model/scaler.pkl")
json.dump({"threshold": best_t}, open("model/config.json","w"))

print("Model ready")