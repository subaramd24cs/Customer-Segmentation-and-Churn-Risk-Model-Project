import numpy as np


def segment_customers(df):
    result = df.copy()
    tenure = result["TenureMonths"].fillna(0)
    charges = result["MonthlyCharges"].fillna(0)
    tickets = result["SupportTickets"].fillna(0)

    conditions = [
        (tickets >= 4) | (result["ContractType"].astype(str).str.lower().eq("month-to-month") & (tenure <= 6)),
        (tenure >= 36) & (charges >= charges.median()),
        (tenure >= 24) & (tickets <= 1),
        (tenure <= 12),
    ]
    choices = ["At-Risk Customers", "High Value Customers", "Loyal Customers", "New Customers"]
    result["CustomerSegment"] = np.select(conditions, choices, default="Low Engagement Customers")
    return result


SEGMENT_DESCRIPTIONS = {
    "Loyal Customers": "Established customers with low ticket volume.",
    "High Value Customers": "Long-tenure customers with monthly charges at or above the dataset median.",
    "New Customers": "Customers with 12 months or less tenure.",
    "At-Risk Customers": "Customers with at least four support tickets, or month-to-month customers with six months or less tenure.",
    "Low Engagement Customers": "Customers not assigned by the higher-priority rules.",
}
