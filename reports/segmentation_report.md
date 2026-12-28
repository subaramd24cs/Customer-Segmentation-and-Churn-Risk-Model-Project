# Customer Segmentation Report

## Method

The project uses deterministic rule-based segmentation rather than inventing clusters or fake results. Customers are assigned by priority:

1. **At-Risk Customers:** 4+ support tickets, or month-to-month contract with 6 or fewer months tenure.
2. **High Value Customers:** 36+ months tenure and monthly charges at or above the dataset median.
3. **Loyal Customers:** 24+ months tenure and 1 or fewer support tickets.
4. **New Customers:** 12 or fewer months tenure.
5. **Low Engagement Customers:** remaining customers.

The priority order prevents customers from receiving multiple segments and makes assignments auditable. “Low engagement” is a residual segment, not evidence of measured product usage because the dataset contains no usage/engagement metric.

## Features

- TenureMonths
- MonthlyCharges
- SupportTickets
- ContractType

## Results

Generated results are written to `outputs/customer_segments.csv` and contain only actual records from the EdVyro source dataset. Segment counts should be read from that file or the dashboard because counts depend on the actual downloaded records.
