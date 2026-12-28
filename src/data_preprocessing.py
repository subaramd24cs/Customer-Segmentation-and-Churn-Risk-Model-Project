from pathlib import Path

import numpy as np
import pandas as pd


def load_data(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return pd.read_csv(path)


def clean_data(df):
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()
    for column in cleaned.columns:
        if cleaned[column].dtype == "object":
            cleaned[column] = cleaned[column].astype(str).str.strip()
            cleaned[column] = cleaned[column].replace({"": np.nan, "nan": np.nan, "None": np.nan})

    numeric_columns = [
        "Age", "TenureMonths", "MonthlyCharges", "TotalCharges", "SupportTickets"
    ]
    for column in numeric_columns:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    if "CustomerID" in cleaned.columns:
        cleaned = cleaned.dropna(subset=["CustomerID"])
        cleaned = cleaned.drop_duplicates(subset=["CustomerID"])

    for column in numeric_columns:
        if column in cleaned.columns:
            cleaned[column] = cleaned[column].fillna(cleaned[column].median())

    for column in cleaned.columns:
        if column not in numeric_columns and cleaned[column].dtype == "object":
            mode = cleaned[column].mode(dropna=True)
            cleaned[column] = cleaned[column].fillna(mode.iloc[0] if not mode.empty else "Unknown")

    if "TotalCharges" in cleaned.columns and "MonthlyCharges" in cleaned.columns and "TenureMonths" in cleaned.columns:
        inconsistent = cleaned["TotalCharges"].isna() | cleaned["MonthlyCharges"].isna()
        cleaned.loc[inconsistent, "TotalCharges"] = (
            cleaned.loc[inconsistent, "MonthlyCharges"] * cleaned.loc[inconsistent, "TenureMonths"]
        )

    cleaned["TenureMonths"] = cleaned["TenureMonths"].clip(lower=0)
    cleaned["MonthlyCharges"] = cleaned["MonthlyCharges"].clip(lower=0)
    cleaned["TotalCharges"] = cleaned["TotalCharges"].clip(lower=0)
    cleaned["SupportTickets"] = cleaned["SupportTickets"].clip(lower=0)
    return cleaned


def data_quality_report(raw, cleaned):
    return pd.DataFrame([
        {"Metric": "Raw rows", "Value": len(raw)},
        {"Metric": "Cleaned rows", "Value": len(cleaned)},
        {"Metric": "Duplicate rows removed", "Value": int(raw.duplicated().sum())},
        {"Metric": "Raw missing cells", "Value": int(raw.isna().sum().sum())},
        {"Metric": "Cleaned missing cells", "Value": int(cleaned.isna().sum().sum())},
    ])
