from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.churn_risk_model import MAX_POINTS, risk_category_metrics
from src.recommendations import build_recommendations
from src.segmentation import SEGMENT_DESCRIPTIONS


BASE = Path(__file__).resolve().parent
DATA_PATH = BASE / "outputs" / "customer_risk_scores.csv"

st.set_page_config(page_title="Customer Segmentation & Churn Risk", layout="wide", page_icon="📊")
st.markdown(
    """
    <style>
    .stApp { background: #f5f9fc; }
    [data-testid="stHeader"] { background: rgba(245,249,252,.9); }
    [data-testid="stMetric"] { background: white; border-left: 4px solid #1e88d8; border-radius: 8px; padding: 12px; }
    h1,h2,h3 { color:#102a43; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


df = load_data()
if "ChurnFlag" not in df.columns and "Churn" in df.columns:
    df["ChurnFlag"] = df["Churn"].astype(str).str.lower().eq("yes").astype(int)

st.title("Customer Segmentation & Churn Risk Model")
st.caption("Explainable customer analytics • actual EdVyro sample dataset")

with st.sidebar:
    st.header("Filters")
    segment = st.multiselect("Customer Segment", sorted(df["CustomerSegment"].dropna().unique()), key="segment")
    risk = st.multiselect("Risk Category", ["Low Risk", "Medium Risk", "High Risk"], key="risk")
    contract = st.multiselect("Contract Type", sorted(df["ContractType"].dropna().unique()), key="contract")
    payment = st.multiselect("Payment Method", sorted(df["PaymentMethod"].dropna().unique()), key="payment")
    tenure_max = int(df["TenureMonths"].max())
    tenure = st.slider("Maximum Customer Tenure (months)", 0, tenure_max, tenure_max, key="tenure")
    if st.button("Reset Filters", use_container_width=True):
        for key in ("segment", "risk", "contract", "payment", "tenure"):
            st.session_state.pop(key, None)
        st.rerun()


filtered = df.copy()
if segment:
    filtered = filtered[filtered["CustomerSegment"].isin(segment)]
if risk:
    filtered = filtered[filtered["RiskCategory"].isin(risk)]
if contract:
    filtered = filtered[filtered["ContractType"].isin(contract)]
if payment:
    filtered = filtered[filtered["PaymentMethod"].isin(payment)]
filtered = filtered[filtered["TenureMonths"] <= tenure]

tabs = st.tabs([
    "Overview", "Customer Segmentation", "Churn Risk Analysis",
    "Risk Distribution", "Recommendations", "Data Quality",
    "Model Validation", "Download Reports",
])

with tabs[0]:
    st.subheader("Executive Overview")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Customers", len(filtered))
    c2.metric("Total Segments", filtered["CustomerSegment"].nunique())
    c3.metric("High-Risk", int(filtered["RiskCategory"].eq("High Risk").sum()))
    c4.metric("Medium-Risk", int(filtered["RiskCategory"].eq("Medium Risk").sum()))
    c5.metric("Low-Risk", int(filtered["RiskCategory"].eq("Low Risk").sum()))
    c6.metric("Overall Churn Rate", f"{filtered['ChurnFlag'].mean()*100:.1f}%")

    col1, col2 = st.columns(2)
    seg_counts = filtered["CustomerSegment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Customers"]
    col1.plotly_chart(px.pie(seg_counts, names="Segment", values="Customers", title="Customer Segment Distribution"), use_container_width=True)
    risk_counts = filtered["RiskCategory"].value_counts().reset_index()
    risk_counts.columns = ["Risk Category", "Customers"]
    col2.plotly_chart(px.pie(risk_counts, names="Risk Category", values="Customers", hole=.55, title="Churn Risk Distribution"), use_container_width=True)

with tabs[1]:
    st.subheader("Customer Segmentation")
    st.write("Segments are assigned in priority order using tenure, contract, support tickets, and monthly charges.")
    counts = filtered["CustomerSegment"].value_counts().rename_axis("Segment").reset_index(name="Customers")
    st.plotly_chart(px.bar(counts, x="Segment", y="Customers", color="Segment", title="Segment Counts"), use_container_width=True)
    desc = pd.DataFrame(SEGMENT_DESCRIPTIONS.items(), columns=["Segment", "Business Meaning"])
    st.dataframe(desc, use_container_width=True, hide_index=True)

with tabs[2]:
    st.subheader("Churn Risk Analysis")
    if len(filtered):
        churn_by_segment = filtered.groupby("CustomerSegment", as_index=False)["ChurnFlag"].mean()
        churn_by_segment["ChurnRate"] = churn_by_segment["ChurnFlag"] * 100
        st.plotly_chart(px.bar(churn_by_segment, x="CustomerSegment", y="ChurnRate", title="Churn Rate by Segment (%)"), use_container_width=True)
    c1, c2 = st.columns(2)
    contract_churn = filtered.assign(ChurnRate=filtered["ChurnFlag"]*100).groupby("ContractType", as_index=False)["ChurnRate"].mean()
    c1.plotly_chart(px.bar(contract_churn, x="ContractType", y="ChurnRate", title="Contract Type — Churn Rate"), use_container_width=True)
    payment_churn = filtered.assign(ChurnRate=filtered["ChurnFlag"]*100).groupby("PaymentMethod", as_index=False)["ChurnRate"].mean()
    c2.plotly_chart(px.bar(payment_churn, x="PaymentMethod", y="ChurnRate", title="Payment Method — Churn Rate"), use_container_width=True)
    tenure_churn = filtered.assign(TenureBand=pd.cut(filtered["TenureMonths"], bins=[-1,6,12,24,36,100], labels=["<=6","7-12","13-24","25-36","37+"])).groupby("TenureBand", observed=True)["ChurnFlag"].mean().mul(100).rename("ChurnRate").reset_index()
    st.plotly_chart(px.bar(tenure_churn, x="TenureBand", y="ChurnRate", title="Tenure vs Churn (%)"), use_container_width=True)

with tabs[3]:
    st.subheader("Risk Score Distribution")
    st.plotly_chart(px.histogram(filtered, x="ChurnRiskScore", nbins=20, title="Churn Risk Score Distribution"), use_container_width=True)
    st.caption(f"The normalized score uses a maximum of {MAX_POINTS} rule points; categories are Low 0–30, Medium 31–60, High 61–100.")

with tabs[4]:
    st.subheader("Customer Recommendations")
    recommendations = build_recommendations(filtered)
    st.dataframe(recommendations, use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader("Data Quality Summary")
    quality_path = BASE / "outputs" / "data_quality.csv"
    st.dataframe(pd.read_csv(quality_path), use_container_width=True, hide_index=True)
    st.write("Missing values in processed dataset:")
    missing = filtered.isna().sum().rename("Missing Values").rename_axis("Column").reset_index()
    st.dataframe(missing, use_container_width=True, hide_index=True)

with tabs[6]:
    st.subheader("Model Validation")
    validation = risk_category_metrics(filtered)
    if not validation.empty:
        validation["ChurnRate"] = (validation["ChurnRate"]*100).round(1).astype(str) + "%"
        st.dataframe(validation, use_container_width=True, hide_index=True)
    st.info("This is an explainable rule-based risk score, not a calibrated churn probability or predictive classifier. Small sample sizes make category metrics indicative.")
    st.write("Scoring formula: normalized score = sum of tenure, contract, support-ticket and payment points / 83 × 100.")

with tabs[7]:
    st.subheader("Download Reports")
    st.download_button("Download filtered risk scores", filtered.to_csv(index=False), "filtered_customer_risk_scores.csv", "text/csv")
    st.download_button("Download recommendations", build_recommendations(filtered).to_csv(index=False), "customer_recommendations.csv", "text/csv")
    st.download_button("Download cleaned dataset", pd.read_csv(BASE / "data" / "cleaned_customer_churn.csv").to_csv(index=False), "cleaned_customer_churn.csv", "text/csv")
