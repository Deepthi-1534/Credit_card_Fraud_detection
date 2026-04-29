import streamlit as st
import requests
import pandas as pd

st.title("Fraud Detection Dashboard")

# Fraud data
fraud = requests.get("http://127.0.0.1:8000/fraud").json()

if fraud:
    df = pd.DataFrame(fraud)
    st.subheader("Fraud Records")
    st.dataframe(df)

    st.subheader("Fraud Probability Distribution")
    st.line_chart(df["fraud_prob"])
else:
    st.write("No fraud data")

# Campaigns
st.subheader(" Attack Campaigns")
campaigns = requests.get("http://127.0.0.1:8000/campaigns").json()

if campaigns:
    cdf = pd.DataFrame(campaigns)
    st.dataframe(cdf)

    
else:
    st.write("No campaigns yet")