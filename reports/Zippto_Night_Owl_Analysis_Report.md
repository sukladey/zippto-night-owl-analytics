# ZIPPTO NIGHT OWL
## The Economics of Late-Night Delivery

**Project:** India AI Open Round 2 — Data Analyst (Build)  
**Analysis period:** 3 August – 22 November 2026  
**Night operations:** 00:00–04:00 IST  
**Launch date:** 28 September 2026  
**Technology:** Python, Pandas, NumPy, SciPy, Plotly, Streamlit, SQL

---

## 1. Executive Summary

This project evaluates the operational performance, customer behaviour, and unit economics of late-night food delivery across Bengaluru, Gurugram, Hyderabad, and Mumbai.

The cleaned dataset contains **316,981 delivered orders**. Since night operations launched, 173,726 delivered orders were recorded, of which 29,343 were placed during the night window.

Night demand demonstrates strong customer retention and better on-time performance than daytime orders. However, after allocating fixed night-store costs, night operations generate a negative contribution of **₹24.36 per order**, compared with a positive daytime contribution of ₹94.88 per order.

The free-delivery experiment increased order frequency but did not establish a statistically significant conversion improvement. It also reduced contribution per assigned user.

**Recommendation:** Do not expand night operations or introduce universal free delivery without targeted city-level and customer-level profitability improvements.

---

## 2. Data Quality and Preparation

The supplied dataset contained orders, customers, stores, riders, experiment assignments, hourly rider costs, and cost assumptions.

### Issues identified and corrections

| Data quality issue | Finding | Treatment |
|---|---:|---|
| Duplicate order IDs | 3,702 extra rows | Removed duplicate records after consistency checks |
| Exact duplicate rows | 1,133 | Identified during duplicate audit |
| City spelling variations | 13 spellings across 4 cities | Standardised using the stores master |
| City mismatches | 57,029 rows | Replaced order city with canonical store city |
| Mixed timestamp formats | 102,224 UTC-stamped rows and 238,025 local-naive rows | Converted to a consistent IST timeline |
| Test orders | 917 raw rows | Removed test records after deduplication |
| Cancelled orders | 8,661 after deduplication | Excluded from delivered-order analysis |
| Refund records | 10,128 raw rows; 10,005 unique refund IDs | Deduplicated and linked to original orders |

### Final validation

- Clean delivered orders: **316,981**
- Clean refund records: **10,005**
- Duplicate delivered IDs remaining: **0**
- Duplicate refund IDs remaining: **0**
- Unmatched refund links: **0**
- Test orders remaining: **0**
- Missing delivery durations in delivered orders: **0**
- Unparseable timestamps: **0**

Refunds were retained separately as negative GMV and negative revenue records, rather than being treated as delivered orders.

---

## 3. Business Questions and Answers

All launch-period analyses use orders dated 28 September 2026 onwards.

| # | Business question | Result |
|---|---|---|
| 1 | How many cleaned delivered orders are present? | **316,981** across 16 weeks |
| 2 | Which city generated the highest net GMV? | **Bengaluru — ₹3.21 crore** |
| 3 | What percentage of launch-period orders were placed at night? | **16.89%** |
| 4 | What was the GMV AOV for night vs day? | **Night ₹475.08; Day ₹575.30** |
| 5 | What was the on-time delivery rate? | **Night 80.31%; Day 66.58%** |
| 6 | What was contribution per order after costs? | **Night -₹24.36; Day ₹94.88** |
| 7 | Which city had the most negative night contribution per order? | **Hyderabad — -₹54.67** |
| 8 | What was the night repeat-customer rate? | **85.72%** |
| 9 | What was the GMV refund rate? | **Night 2.72%; Day 1.81%** |
| 10 | How many duplicate order rows were removed? | **3,702 extra rows** |
| 11 | How many raw rows had UTC timestamps? | **102,224** |
| 12 | What was the free-delivery experiment's effect on night orders per assigned user? | **+14.86% frequency lift; contribution per assigned user decreased** |

### City net GMV

| City | Net GMV | Rank |
|---|---:|---:|
| Bengaluru | ₹3,21,23,771.74 | 1 |
| Mumbai | ₹2,91,64,027.49 | 2 |
| Gurugram | ₹1,70,17,372.66 | 3 |
| Hyderabad | ₹1,68,15,852.52 | 4 |

Net GMV is delivered GMV adjusted for linked refunds.

---

## 4. Night vs Day Unit Economics

### Contribution methodology

Net revenue is calculated as:

`0.22 × (GMV − Discount) + Delivery Fee`

Contribution is calculated after:
- Rider cost, based on the supplied hourly rider-cost table.
- Packaging cost of ₹7 per delivered order.
- Refund-related negative revenue.
- Fixed night-store operating costs.

Fixed night-store cost:

`16 stores × ₹2,300 × 56 calendar nights = ₹20,60,800`

The calculation includes store-nights with zero orders.

### Contribution summary

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| GMV | ₹1,39,40,154.26 | ₹8,30,63,651.18 |
| Revenue after refunds | ₹32,53,201.95 | ₹1,97,36,432.55 |
| Rider cost | ₹17,01,894 | ₹50,26,270 |
| Packaging cost | ₹2,05,401 | ₹10,10,681 |
| Fixed night-store cost | ₹20,60,800 | ₹0 |
| Total contribution | **-₹7,14,893.05** | **₹1,36,99,481.55** |
| Contribution per order | **-₹24.36** | **₹94.88** |

### City-level night contribution

| City | Night orders | Contribution after fixed cost | Contribution/order |
|---|---:|---:|---:|
| Bengaluru | 10,070 | -₹47,252.86 | -₹4.69 |
| Mumbai | 8,973 | -₹1,10,717.87 | -₹12.34 |
| Gurugram | 5,239 | -₹2,80,221.90 | -₹53.49 |
| Hyderabad | 5,061 | -₹2,76,700.42 | -₹54.67 |

Bengaluru is closest to night profitability. Hyderabad has the weakest night contribution per order.

### Key interpretation

Night operations generate positive contribution before fixed store costs, but the fixed cost allocation turns the overall night segment unprofitable.

This distinction matters: the problem is not simply rider cost or low demand. Store utilisation and fixed operating cost absorption are central to the economics.

---

## 5. Customer Behaviour and Service Quality

### Repeat behaviour

- Night customers: 8,968
- Customers placing two or more night orders: 7,687
- Night repeat rate: **85.72%**

This indicates strong repeat behaviour among customers who placed at least one night order during the analysis period.

### Delivery performance

- Night on-time rate: **80.31%**
- Day on-time rate: **66.58%**

Night delivery performance is 13.73 percentage points higher.

### Refund performance

- Night refund rate: **2.72%**
- Day refund rate: **1.81%**

Night refunds are 0.91 percentage points higher. The difference should be investigated through cancellation, fulfilment, restaurant, and service-quality breakdowns.

---

## 6. Free-Delivery Experiment

The experiment dataset contains 42,000 assigned users. Each customer appears once in the assignment population.

| Group | Assigned users | Night converters | Night orders |
|---|---:|---:|---:|
| Control | 20,902 | 4,426 | 13,589 |
| Free delivery | 21,098 | 4,542 | 15,754 |

### Assignment balance checks

- 42,000 assignment rows and 42,000 unique customers.
- No duplicate customer assignments were found.
- Both groups represented all four operating cities.
- Average days since signup: 256.57 for control and 253.62 for treatment.
- Maximum absolute difference in city share: 0.50 percentage points.

These checks indicate reasonable balance on the measured characteristics. They do not independently establish that assignment was random.

### Experiment outcomes

| Metric | Control | Free delivery |
|---|---:|---:|
| Night conversion rate | 21.1750% | 21.5281% |
| Night orders per assigned user | 0.6501 | 0.7467 |
| Night orders per converting user | 3.07 | 3.47 |
| Night AOV | INR 474.54 | INR 475.54 |
| Contribution per assigned user | INR 38.44 | INR 25.71 |

### Statistical findings

**Conversion rate**

- Absolute difference: +0.3531 percentage points.
- Relative difference: approximately +1.67%.
- Two-proportion z-statistic: approximately 0.883.
- Two-sided p-value: approximately 0.377.
- Interpretation: The conversion-rate difference is not statistically significant at the 5% level.

**Night order frequency per assigned user**

- Control mean: 0.6501 orders.
- Treatment mean: 0.7467 orders.
- Relative lift: approximately 14.86%.
- Welch t-statistic: approximately 6.39.
- Two-sided p-value: approximately 1.64e-10.
- 95% confidence interval for the mean difference: approximately +0.067 to +0.126 orders per assigned user.
- Interpretation: Treatment users placed significantly more night orders per assigned user.

**Contribution per assigned user**

- Control mean: INR 38.4422.
- Treatment mean: INR 25.7081.
- Difference (treatment minus control): approximately -INR 12.73.
- Relative decrease: approximately 33.13%.
- Welch t-statistic for control minus treatment: approximately 15.48.
- Two-sided p-value: approximately 7.31e-54.
- 95% confidence interval for control minus treatment: approximately INR 11.12 to INR 14.35.
- Interpretation: Contribution per assigned user was significantly lower in the free-delivery group.

The contribution comparison includes order-level net revenue, rider cost, packaging cost and linked refund revenue adjustments. It excludes common fixed night-store costs, which are included separately in the overall night economics.

### Experiment conclusion

Free delivery increased night-order frequency, but did not produce a statistically significant improvement in the percentage of users who ordered. It also reduced contribution per assigned user significantly.

The evidence therefore does not support a blanket free-delivery rollout. Targeted incentives should be tested against incremental contribution, not order volume alone.

The weekly treatment lift declined over the observation period. This is descriptive evidence of a changing response over time, not proof of a causal novelty effect.

### Statistical limitations

- Tests assume independent assigned users and valid group assignment.
- Balance checks cover city and signup-date tenure, not every possible baseline characteristic.
- The order-frequency and contribution tests compare user-level outcomes, including users with zero night orders.
- Statistical significance does not remove the need to verify implementation, assignment integrity and business relevance.
- The experiment's variable contribution comparison excludes common fixed store costs.

---

## 7. CFO Recommendation

### Decision

**Do not universally expand night operations or introduce blanket free delivery. Prioritise targeted profitability improvements.**

### Three supporting findings

1. Night contribution is negative at **INR 24.36 per order**, while day contribution is positive at INR 94.88.
2. Bengaluru is closest to night profitability at -INR 4.69 per order, whereas Hyderabad and Gurugram have substantially weaker night economics.
3. Free delivery increased night-order frequency by 14.86% but reduced contribution per assigned user by approximately INR 12.73, or 33.13%.

### Recommended actions

- Prioritise Bengaluru for controlled night-demand optimisation.
- Review Hyderabad and Gurugram store utilisation and fixed-cost absorption.
- Test minimum-basket thresholds and targeted customer incentives instead of universal free delivery.
- Investigate the higher night GMV refund rate.
- Monitor fully allocated contribution per order, variable contribution per assigned user, repeat behaviour and service quality before expanding operations.

### Risks and limitations

- The analysis uses a supplied historical dataset, not verified live company operations.
- The analysis period covers a limited number of post-launch weeks.
- Contribution estimates depend on the supplied cost assumptions.
- Experiment balance checks do not prove the assignment mechanism was random.
- The weekly experiment lift is descriptive and should not independently be interpreted as proof of a causal novelty effect.
- The AOV comparison is descriptive; repeated orders from the same customers require user-level methods for valid inference.
## 8. AI Usage and Judgment

### Where AI helped

AI assistance was used to support project planning, code development, debugging, analytical interpretation, and report structuring.

Python and statistical libraries performed the actual data transformations, calculations, and statistical tests.

### How results were checked

- Duplicate IDs and conflicting records were audited.
- Timestamp conversion was validated.
- City mappings were reconciled against the stores master.
- Refunds were linked back to original delivered orders.
- Cleaned order counts and financial totals were reconciled.
- City-level and overall contribution calculations were compared.
- Experiment group totals and assigned-user denominators were validated.

### Where automated interpretation required caution

An increase in order frequency could appear to support free delivery. However, contribution per assigned user decreased significantly.

The business decision therefore uses profitability evidence, not order growth alone.

---

## 9. Technical Implementation

| Layer | Tools |
|---|---|
| Data cleaning and transformation | Python, Pandas, NumPy |
| Statistical analysis | SciPy |
| Visualisation | Plotly |
| Interactive dashboard | Streamlit |
| Data storage and outputs | CSV, structured project files |
| Development | VS Code, Git |

The dashboard provides filters for city, day/night segment, and date range, alongside executive KPIs, weekly trends, city performance, contribution analysis, customer behaviour, and experiment results.

---

## 10. Final Conclusion

Late-night delivery demonstrates meaningful customer engagement, strong repeat behaviour, and better on-time performance than daytime operations.

However, strong demand does not automatically translate into profitability.

The analysis shows that fixed store costs materially affect night economics, while universal free delivery increases frequency without improving contribution.

The recommended strategy is to optimise city-level economics, improve refund performance, and use targeted experiments before scaling late-night operations.

**The central business insight: profitable growth matters more than order growth alone.**
