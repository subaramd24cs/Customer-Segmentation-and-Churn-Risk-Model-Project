# Churn Risk Report

## Formula

The explainable score is the sum of supported rule points, normalized to 0–100:

`ChurnRiskScore = 100 × RawRiskPoints / 83`, rounded to the nearest integer.

Maximum points are:

| Factor | Condition | Points | Rationale |
|---|---|---:|---|
| Tenure | <=6 months | 25 | Short tenure is strongly associated with early churn in the sample |
| Tenure | 7–12 months | 15 | Moderate early-tenure risk |
| Contract | Month-to-month | 30 | Lower commitment may increase switching flexibility |
| Support | 4+ tickets | 20 | High service burden |
| Support | 2–3 tickets | 10 | Moderate service burden |
| Payment | Debit Card | 8 | Sample churn rate exceeds overall sample rate |
| Payment | UPI | 7 | Sample churn rate exceeds overall sample rate |

Payment weights are descriptive of this sample, not proven causal effects. The dataset contains no previous-churn field, so no previous-churn predictor is used. Monthly charges are not included because the observed sample does not provide enough evidence to justify a positive charge-risk rule.

## Categories

- Low Risk: 0–30
- Medium Risk: 31–60
- High Risk: 61–100

## Validation

The target `Churn` is used only to analyze observed outcomes and never included in the score formula or used as a predictor of itself. Outputs include category distributions and churn rates by category. Small sample size and selection are limitations. This rule-based score should not be described as a calibrated predictive probability or assigned predictive accuracy without out-of-sample validation.
