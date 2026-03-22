import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import IsolationForest
import ollama


def generate_explanation(amount, bank, risk_score):

    prompt = f"""
    Explain why this transaction is risky:

    Amount: {amount}
    Bank: {bank}
    Risk Score: {risk_score}

    Keep it simple and short.
    """

    try:
        response = ollama.chat(
            model='llama3',
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response['message']['content']

    except Exception as e:
        return f"Error: {str(e)}"

# --------------------------
# STREAMLIT UI
# --------------------------

st.set_page_config(page_title="AML Risk Analytics", layout="wide")

st.title("🏦 Advanced AML Risk Analytics Dashboard")

# --------------------------
# Load Dataset
# --------------------------

@st.cache_data
def load_data():
    return pd.read_csv("aml_large_dataset_300k.csv")

data = load_data()

# --------------------------
# Machine Learning Model
# --------------------------

ml_features = data[["Amount", "RiskScore"]]

model = IsolationForest(contamination=0.02, random_state=42)

data["Anomaly"] = model.fit_predict(ml_features)
data["Anomaly"] = data["Anomaly"].map({1: "Normal", -1: "Suspicious"})

# --------------------------
# Sidebar Filters
# --------------------------

st.sidebar.header("Transaction Search")

bank = st.sidebar.selectbox("Select Bank", sorted(data["Bank"].unique()))

amount = st.sidebar.number_input("Enter Transaction Amount", min_value=0, step=1000)

st.sidebar.write("Dataset size:", len(data))

# --------------------------
# Exact Transactions
# --------------------------

exact_transactions = data[
    (data["Bank"] == bank) &
    (data["Amount"] == amount)
]

st.subheader("Customers with Exact Transaction")

if len(exact_transactions) > 0:
    st.dataframe(exact_transactions.head(50))
else:
    st.info("No exact transaction found")

# --------------------------
# Nearby Transactions
# --------------------------

st.subheader("Nearby Transactions (±5000)")

nearby = data[
    (data["Amount"] >= amount - 5000) &
    (data["Amount"] <= amount + 5000)
]

st.dataframe(nearby.head(50))

# --------------------------
# Fraud Risk Gauge
# --------------------------

st.subheader("Fraud Risk Score")

risk_score = None

if len(exact_transactions) > 0:
    risk_score = int(exact_transactions.iloc[0]["RiskScore"])
elif len(nearby) > 0:
    risk_score = int(nearby["RiskScore"].mean())

if risk_score is not None:

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_score,
        title={'text': "Fraud Risk Score"},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 30], 'color': "#2ecc71"},
                {'range': [30, 50], 'color': "#f1c40f"},
                {'range': [50, 70], 'color': "#e67e22"},
                {'range': [70, 100], 'color': "#e74c3c"}
            ],
        }
    ))

    st.plotly_chart(fig, use_container_width=True)

    # ✅ CORRECT (no return here)
    if risk_score >= 70:
        st.error("⚠ High Risk Transaction - Needs Review")
    elif risk_score >= 50:
        st.warning("Medium Risk - Monitor")
    else:
        st.success("Low Risk Transaction")

    # --------------------------
    # 🧠 AI EXPLANATION
    # --------------------------

    st.subheader("🧠 AI Explanation")

    explanation = generate_explanation(amount, bank, risk_score)

    st.info(explanation)

else:
    st.info("Risk score unavailable")

# --------------------------
# Risk Category
# --------------------------

st.subheader("Risk Category Distribution")

def classify_risk(score):
    if score >= 70:
        return "Critical"
    elif score >= 50:
        return "High"
    elif score >= 30:
        return "Medium"
    else:
        return "Low"

data["RiskCategory"] = data["RiskScore"].apply(classify_risk)

risk_counts = data["RiskCategory"].value_counts()

fig_risk = go.Figure(data=[go.Pie(
    labels=risk_counts.index,
    values=risk_counts.values,
    hole=0.5
)])

st.plotly_chart(fig_risk, use_container_width=True)