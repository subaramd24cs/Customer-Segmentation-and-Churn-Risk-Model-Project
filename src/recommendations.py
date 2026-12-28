def recommendation_for(row):
    category = row["RiskCategory"]
    segment = row["CustomerSegment"]
    if category == "High Risk":
        action = "Priority retention campaign: personal outreach, support review, contract/pricing review"
    elif category == "Medium Risk":
        action = "Engagement campaign: proactive check-in, usage guidance, and satisfaction follow-up"
    else:
        action = "Maintain satisfaction; offer loyalty benefits and monitor for behavioral change"
    if segment == "At-Risk Customers":
        action += "; assign account-care escalation"
    return action


def build_recommendations(df):
    result = df.copy()
    result["RecommendedAction"] = result.apply(recommendation_for, axis=1)
    columns = [
        "CustomerID", "CustomerSegment", "ChurnRiskScore", "RiskCategory",
        "MainRiskReasons", "RecommendedAction"
    ]
    return result[columns]
