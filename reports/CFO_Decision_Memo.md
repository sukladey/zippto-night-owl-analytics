# CFO Decision Memo
## Zippto Night Owl - Late-Night Delivery Economics

**Decision: Do not expand late-night delivery universally yet.**

Continue night operations selectively while improving city-level unit economics. Do not introduce blanket free delivery.

### Three findings

1. **Night operations are currently loss-making.**

   Across 29,343 night orders, fully allocated contribution was -INR 714,893.05, or -INR 24.36 per order. Day orders generated INR 94.88 per order.

2. **Night customers show strong repeat behaviour.**

   Of 8,968 customers who placed at least one night order, 7,687 placed two or more. The night repeat rate was 85.72%.

3. **Free delivery increased order frequency but reduced profitability.**

   Night orders per assigned user increased from 0.6501 to 0.7467, a 14.86% lift. However, contribution per assigned user fell from INR 38.44 to INR 25.71, a 33.13% decrease.

### Experiment validation

The experiment included 42,000 unique assigned customers:
- Control: 20,902 users.
- Free delivery: 21,098 users.
- Both groups represented all four operating cities.
- Average days since signup were 256.57 for control and 253.62 for treatment.
- The largest city-share difference between groups was 0.50 percentage points.

**Statistical results:**

| Outcome | Treatment effect | p-value | Interpretation |
|---|---:|---:|---|
| Night conversion rate | +0.353 percentage points | 0.377 | Not statistically significant |
| Night orders per assigned user | +14.86% | 1.64e-10 | Statistically significant increase |
| Contribution per assigned user | -INR 12.73 | 7.31e-54 | Statistically significant decrease |

The order-frequency difference was estimated using a Welch two-sample t-test. The contribution difference was also evaluated using a Welch two-sample t-test.

The experiment shows a statistically significant increase in ordering frequency alongside a statistically significant decrease in contribution per assigned user. Conversion improvement was not statistically significant.

### Recommended actions

- Avoid a blanket free-delivery rollout.
- Test targeted incentives with minimum basket values.
- Prioritise cost and demand improvements in Hyderabad and Gurugram.
- Review store-level fixed costs and night staffing utilisation.
- Evaluate incentives using incremental contribution, not order volume alone.
- Continue monitoring contribution per order, repeat rate, refunds and on-time delivery.

### Key risks and limitations

- The analysis covers four cities and the available observation period only.
- Night store costs are allocated across 56 calendar nights, including nights with zero orders.
- Experiment balance checks covered city distribution and signup-date tenure; they do not independently prove the assignment mechanism was random.
- Statistical tests assume independent assigned users and valid group assignment.
- The experiment contribution comparison excludes common fixed store costs. Those costs are included separately in overall night economics.
- Historical performance does not guarantee future demand or profitability.

### Final recommendation

Retain night operations selectively, but make expansion conditional on positive fully allocated contribution and sustained service quality.

Test targeted free-delivery incentives only where incremental contribution can justify the subsidy.

**The central decision principle: profitable growth matters more than order growth alone.**
