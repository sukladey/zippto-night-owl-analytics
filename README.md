# ZIPPTO NIGHT OWL
## The Economics of Late-Night Delivery

**India AI Open — Round 2 | Data Analyst (Build)**

Zippto Night Owl is an end-to-end analytics project investigating whether late-night food delivery is operationally reliable, attractive to customers, and financially sustainable across Bengaluru, Gurugram, Hyderabad, and Mumbai.

The analysis covers 3 August–22 November 2026. Night operations are defined as orders placed between 00:00 and 04:00 IST. The launch date is 28 September 2026.

## Business Problem

Late-night delivery can generate additional demand, but its economics may differ from daytime operations because of rider costs, store operating costs, order frequency, refunds, and customer incentives.

This project evaluates:

- Night versus day demand and customer behaviour.
- City-level GMV and contribution economics.
- Delivery performance and refund rates.
- Night customer repeat behaviour.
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
| Night contribution per order | -₹24.36 |
| Day contribution per order | ₹94.88 |
| Free-delivery order-frequency lift | +14.86% |
| Free-delivery contribution per assigned user | ₹12.73 lower |

### Business Recommendation

Do not universally expand night operations or introduce blanket free delivery.

Prioritise city-level profitability improvements, store utilisation, refund reduction, and targeted customer incentives. Higher order frequency alone does not establish improved profitability.

## Analytical Methodology

### 1. Data Quality

- Audited duplicate order IDs and exact duplicate records.
- Standardised city-name variations into four canonical cities.
- Reconciled city values against the store master.
- Converted timestamps into a consistent IST timeline.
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

The free-delivery and control groups are compared using assigned-user-level metrics, confidence intervals, and statistical tests.

The analysis distinguishes order-frequency improvement from conversion and contribution improvement. The observed frequency lift does not imply a profitable incentive.

## Technology Stack

- Python
- Pandas and NumPy
- SciPy
- Plotly
- Streamlit
- MySQL
- ReportLab
- Git and GitHub

## Project Structure

```text
zippto-night-owl-analytics/
├── dashboard/
│   └── app.py
├── data/
├── docs/
├── reports/
│   ├── Zippto_Night_Owl_Analysis_Report.md
│   ├── Zippto_Night_Owl_Analysis_Report.pdf
│   └── CFO_Decision_Memo.md
├── sql/
├── src/
├── tests/
├── README.md
└── requirements.txt
```

## Reports

- [Full Analysis Report (PDF)](reports/Zippto_Night_Owl_Analysis_Report.pdf)
- [Analysis Report (Markdown)](reports/Zippto_Night_Owl_Analysis_Report.md)
- [CFO Decision Memo](reports/CFO_Decision_Memo.md)

## Run Locally

Clone the repository:

```bash
git clone https://github.com/sukladey/zippto-night-owl-analytics.git
cd zippto-night-owl-analytics
```

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

## Limitations

- Results describe the supplied project dataset and should not be treated as live operational performance.
- The analysis does not establish that the observed patterns will generalise to every city or operating period.
- Experiment interpretation depends on valid assignment and the assumptions of the statistical tests.
- The dashboard uses the project's available data and does not claim live integration with a delivery platform.

## Author

**Sukla Dey**

GitHub: [@sukladey](https://github.com/sukladey)

Repository: [Zippto Night Owl Analytics](https://github.com/sukladey/zippto-night-owl-analytics)
