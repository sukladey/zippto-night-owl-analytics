if (Test-Path .\README.md) {
    Write-Host "README.md already exists. Stopping to avoid overwriting it." -ForegroundColor Yellow
}
else {
@'
# ZIPPTO NIGHT OWL
## The Economics of Late-Night Delivery

**India AI Open Round 2 — Data Analyst (Build)**

Zippto Night Owl is an end-to-end data analytics project investigating whether late-night food delivery is operationally reliable, attractive to customers, and financially sustainable across Bengaluru, Gurugram, Hyderabad, and Mumbai.

The analysis covers 3 August–22 November 2026. Night operations are defined as orders placed between 00:00 and 04:00 IST, with a launch date of 28 September 2026.

## Business Problem

Late-night delivery can create additional customer demand, but its economics may differ significantly from daytime operations because of rider costs, store operating costs, order frequency, refunds, and customer incentives.

This project evaluates:
- Night versus day demand and customer behaviour.
- City-level GMV and contribution economics.
- Delivery performance and refund rates.
- Night customer retention and repeat behaviour.
- The effect of a free-delivery experiment on order frequency and profitability.
- Whether night operations should be expanded.

## Key Findings

| Metric | Finding |
|---|---:|
| Clean delivered orders | 316,981 |
| Launch-period delivered orders | 173,726 |
| Launch-period night orders | 29,343 |
| Night order share | 16.89% |
| Night repeat-customer rate | 85.72% |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution per order | -INR 24.36 |
| Day contribution per order | INR 94.88 |
| Free-delivery order-frequency lift | +14.86% |
| Free-delivery contribution per assigned user | INR 12.73 lower |

**Business recommendation:** Do not universally expand night operations or introduce blanket free delivery. Prioritise city-level profitability improvements, store utilisation, refund reduction, and targeted customer incentives.

## Analytical Methodology

### 1. Data Quality
- Audited duplicate order IDs and exact duplicate records.
- Standardised 13 city-name variations into four canonical cities.
- Reconciled city values against the store master.
- Converted UTC-stamped timestamps and local-naive timestamps into a consistent IST timeline.
- Removed test and cancelled orders from delivered-order analysis.
- Deduplicated refunds and linked them to original orders.

### 2. Business and Customer Analytics
- Weekly delivered-order trends.
- Net GMV by city.
- Night order share and average order value.
- On-time delivery and refund rates.
- Customer repeat behaviour.
- City and hour-level contribution economics.

### 3. Unit Economics
Contribution includes revenue after discounts and linked refunds, rider costs, packaging costs, and fixed night-store operating costs.

Fixed night-store cost includes all 16 night-enabled stores over 56 calendar nights, including store-nights with zero orders.

### 4. Experiment Analysis
Compared free-delivery and control groups using assigned-user-level metrics, confidence intervals, and statistical tests. The analysis distinguishes order-frequency improvement from conversion and contribution improvement.

## Technology Stack

- Python
- Pandas and NumPy
- SciPy
- Plotly
- Streamlit
- ReportLab
- Git and GitHub

## Project Structure

```text
zippto-night-owl-analytics/
|
|-- dashboard/
|   |-- app.py
|
|-- data/
|   |-- raw/
|   |-- processed/
|
|-- docs/
|
|-- notebooks/
|
|-- reports/
|   |-- Zippto_Night_Owl_Analysis_Report.md
|   |-- Zippto_Night_Owl_Analysis_Report.pdf
|
|-- sql/
|
|-- src/
|   |-- 01_duplicate_audit.py
|   |-- 02_profile_data.py
|   |-- 03_audit_dimensions.py
|   |-- 04_audit_relationships.py
|   |-- 05_validate_refund_links.py
|   |-- 06_build_clean_data.py
|   |-- 07_validate_clean_data.py
|   |-- 08_weekly_order_analysis.py
|   |-- 09_city_gmv_analysis.py
|   |-- 10_night_order_share.py
|   |-- 11_aov_analysis.py
|   |-- 12_on_time_analysis.py
|   |-- 13_contribution_margin.py
|   |-- 14_night_repeat_rate.py
|   |-- 15_refund_rate_analysis.py
|   |-- 16_experiment_analysis.py
|   |-- 17_experiment_economics_check.py
|   |-- 18_city_hour_economics.py
|   |-- 19_generate_pdf_report.py
|
|-- tests/
|-- README.md
|-- requirements.txt
|-- .gitignore