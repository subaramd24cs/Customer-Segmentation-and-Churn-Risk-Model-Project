import numpy as np
import pandas as pd


MAX_POINTS = 83


def calculate_churn_risk(df):
    result = df.copy()
    tenure = pd.to_numeric(result["TenureMonths"], errors="coerce").fillna(0)
    contracts = result["ContractType"].astype(str).str.lower()
    tickets = pd.to_numeric(result["SupportTickets"], errors="coerce").fillna(0)
    payments = result["PaymentMethod"].astype(str).str.lower()

    result["TenureRiskPoints"] = np.where(tenure <= 6, 25, np.where(tenure <= 12, 15, 0))
    result["ContractRiskPoints"] = np.where(contracts.str.contains("month", na=False), 30, 0)
    result["SupportRiskPoints"] = np.where(tickets >= 4, 20, np.where(tickets >= 2, 10, 0))
    result["PaymentRiskPoints"] = np.where(payments.str.contains("debit", na=False), 8, np.where(payments.str.contains("upi", na=False), 7, 0))

    point_columns = ["TenureRiskPoints", "ContractRiskPoints", "SupportRiskPoints", "PaymentRiskPoints"]
    result["RawRiskPoints"] = result[point_columns].sum(axis=1)
    result["ChurnRiskScore"] = (result["RawRiskPoints"] / MAX_POINTS * 100).clip(0, 100).round().astype(int)
    result["RiskCategory"] = pd.cut(
        result["ChurnRiskScore"],
        bins=[-1, 30, 60, 100],
        labels=["Low Risk", "Medium Risk", "High Risk"],
    ).astype(str)
    result["MainRiskReasons"] = result.apply(_risk_reasons, axis=1)
    return result


def _risk_reasons(row):
    reasons = []
    if row["TenureMonths"] <= 6:
        reasons.append("Tenure 6 months or less")
    elif row["TenureMonths"] <= 12:
        reasons.append("Tenure 12 months or less")
    if "month" in str(row["ContractType"]).lower():
        reasons.append("Month-to-month contract")
    if row["SupportTickets"] >= 4:
        reasons.append("4 or more support tickets")
    elif row["SupportTickets"] >= 2:
        reasons.append("2 or more support tickets")
    payment = str(row["PaymentMethod"]).lower()
    if "debit" in payment:
        reasons.append("Debit Card payment method")
    elif "upi" in payment:
        reasons.append("UPI payment method")
    return "; ".join(reasons) if reasons else "No dominant rule-based risk factor"


def risk_category_metrics(df):
    if "Churn" not in df.columns:
        return pd.DataFrame()
    observed = df.copy()
    observed["ChurnFlag"] = observed["Churn"].astype(str).str.lower().eq("yes").astype(int)
    return observed.groupby("RiskCategory", observed=False).agg(
        Customers=("CustomerID", "count"),
        Churned=("ChurnFlag", "sum"),
    ).assign(ChurnRate=lambda x: x["Churned"] / x["Customers"]).reset_index()
