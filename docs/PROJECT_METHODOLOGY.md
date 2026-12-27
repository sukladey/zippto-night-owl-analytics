# Zippto Night Owl — Project Methodology

## 1. Objective
Evaluate the demand, service quality, customer behaviour and unit economics of late-night food delivery across Bengaluru, Gurugram, Hyderabad and Mumbai.

## 2. Data scope
- Raw orders: 340,249 rows.
- Cleaned delivered orders: 316,981.
- Cleaned refund records: 10,005.
- Analysis period: 3 August–22 November 2026.
- Night operations launch: 28 September 2026.
- Night window: 00:00–04:00 IST.

## 3. Data cleaning
- Removed 3,702 extra rows associated with duplicate order IDs.
- Normalised UTC timestamps and local IST timestamps.
- Standardised 13 city spellings into four canonical cities using the store master.
- Removed test orders and excluded cancelled orders.
- Kept refunds separately and validated their links to delivered orders.
- Validated delivery durations and on-time flags.

## 4. Business metrics
- Net GMV = delivered GMV + negative refund GMV.
- Net revenue = 22% × (GMV − discount) + delivery fee.
- Contribution = net revenue − refund impact − rider cost − packaging cost − allocated night store cost.
- Night store cost = ₹2,300 per night-enabled store per calendar night.
- Night repeat rate = customers with two or more night orders / customers with at least one night order.
- Refund rate = absolute refunded GMV / delivered GMV.

## 5. Experiment methodology
Compared free-delivery and control groups using the customer-level assignment table. Included assigned users with zero night orders. Evaluated conversion, order frequency, GMV and variable contribution per assigned user.

Statistical tests and confidence intervals were calculated in Python. The conversion difference was not statistically significant; order frequency and contribution differences were statistically significant.

## 6. Technology
Python, Pandas, NumPy, SciPy, MySQL, Plotly, Streamlit, ReportLab and Pytest.

## 7. Limitations
Results describe the supplied dataset and observation period. The analysis does not establish that future demand will follow historical patterns. Experiment contribution comparisons exclude common fixed store costs.