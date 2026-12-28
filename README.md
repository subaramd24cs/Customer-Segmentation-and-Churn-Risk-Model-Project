# Customer Segmentation and Churn Risk Model

A beginner-friendly, reproducible analytics project for analyzing the actual EdVyro customer churn sample, assigning explainable customer segments and risk scores, and generating actionable recommendations.

## Project objectives

- Inspect and clean customer records.
- Divide customers into meaningful, auditable segments.
- Produce a transparent 0–100 churn-risk score.
- Identify high-, medium-, and low-risk customers.
- Provide segment and risk-specific retention recommendations.
- Deliver an interactive Streamlit dashboard.

## Features

- Data quality inspection and cleaning
- Rule-based customer segmentation
- Explainable churn-risk scoring
- Risk-category and observed churn analysis
- Filterable dashboard with Plotly charts
- Filtered CSV downloads
- Reproducible source outputs and reports

## Technology stack

Python, Pandas, NumPy, Scikit-learn, Matplotlib, Seaborn, Plotly, Streamlit, Jupyter Notebook, and VS Code.

## Dataset

Source: [EdVyro customer churn sample](https://edvyro.in/datasets/customer_churn_sample.csv)

The project stores the downloaded source as `data/customer_churn_sample.csv`. The available fields include CustomerID, demographics and account fields, tenure, charges, contract, support tickets, payment method, and Churn. Only actual downloaded records are analyzed; no fake customer records are generated.

## Preprocessing

`src/data_preprocessing.py`:

- loads the CSV
- removes duplicate rows and duplicate Customer IDs
- trims text fields
- converts numeric columns
- imputes numeric missing values with medians
- imputes categorical missing values with modes
- validates non-negative operational fields
- writes `data/cleaned_customer_churn.csv`

Assumptions and limitations are also documented in the reports.

## Segmentation methodology

`src/segmentation.py` assigns one segment in priority order:

1. At-Risk: 4+ support tickets, or month-to-month and <=6 months tenure.
2. High Value: >=36 months tenure and monthly charges at/above the dataset median.
3. Loyal: >=24 months tenure and <=1 support ticket.
4. New: <=12 months tenure.
5. Low Engagement: all remaining customers.

The segment is intended as a business interpretation of available fields, not a K-Means or usage-based discovery. The source contains no actual engagement/usage column, so “low engagement” cannot claim to measure usage behavior.

## Churn-risk scoring formula

`src/churn_risk_model.py` sums rule points and normalizes by 83:

`Score = round(Raw Points / 83 × 100)`

| Factor | Condition | Points |
|---|---|---:|
| Tenure | <=6 months | 25 |
| Tenure | 7–12 months | 15 |
| Contract | Month-to-month | 30 |
| Support tickets | 4+ | 20 |
| Support tickets | 2–3 | 10 |
| Payment | Debit Card | 8 |
| Payment | UPI | 7 |

Categories: Low Risk 0–30, Medium Risk 31–60, High Risk 61–100.

Higher monthly charges are not scored because the available sample does not support a positive charge-risk relationship. The target `Churn` is excluded from scoring and used only for analysis/validation.

## Model validation

The dashboard reports category distributions and observed churn rates by category. This is a transparent rule-based score, not a calibrated probability or validated predictive classifier. The 15-row sample is too small for reliable predictive claims. Accuracy, precision, recall, F1, and confusion-matrix metrics are not presented as model performance unless a valid train/test or out-of-sample evaluation is added.

## Recommendation methodology

High-risk records receive priority retention outreach, support review, and contract/pricing review. Medium-risk records receive engagement campaigns and monitoring. Low-risk records receive satisfaction and loyalty actions. Actual customer IDs are preserved.

## Installation

From the project root:

```bash
python -m pip install -r requirements.txt
```

## Run

Generate reproducible outputs:

```bash
python run_project.py
```

Start the dashboard:

```bash
streamlit run app.py
```

Open the URL printed by Streamlit (normally `http://localhost:8501`).

## Project layout

- `data/`: source and cleaned datasets
- `notebooks/`: analysis notebook
- `src/`: preprocessing, segmentation, risk, and recommendation modules
- `outputs/`: generated tables
- `reports/`: methodology reports
- `app.py`: Streamlit dashboard

## Limitations

- The source is a small sample, not a production customer population.
- Payment-category weights describe observed sample rates and may not generalize.
- No prior-churn field was available.
- Segments are business rules, not statistically optimized clusters.
- Risk scores are decision-support rules, not calibrated churn probabilities.
- Data quality and missing-value assumptions should be reviewed before operational use.

## Dashboard screenshot

Run the app and save the resulting view to `screenshots/dashboard.png` for GitHub submission.
