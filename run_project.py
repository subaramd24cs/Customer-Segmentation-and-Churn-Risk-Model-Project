from pathlib import Path

from src.data_preprocessing import clean_data, data_quality_report, load_data
from src.segmentation import segment_customers
from src.churn_risk_model import calculate_churn_risk
from src.recommendations import build_recommendations


BASE = Path(__file__).resolve().parent


def main():
    raw = load_data(BASE / "data" / "customer_churn_sample.csv")
    cleaned = clean_data(raw)
    cleaned.to_csv(BASE / "data" / "cleaned_customer_churn.csv", index=False)

    segmented = segment_customers(cleaned)
    scored = calculate_churn_risk(segmented)
    scored["ChurnFlag"] = scored["Churn"].astype(str).str.lower().eq("yes").astype(int)

    (BASE / "outputs").mkdir(exist_ok=True)
    segmented.to_csv(BASE / "outputs" / "customer_segments.csv", index=False)
    scored.to_csv(BASE / "outputs" / "customer_risk_scores.csv", index=False)
    build_recommendations(scored).to_csv(BASE / "outputs" / "customer_recommendations.csv", index=False)
    data_quality_report(raw, cleaned).to_csv(BASE / "outputs" / "data_quality.csv", index=False)
    print(f"Processed {len(scored)} customer records.")


if __name__ == "__main__":
    main()
