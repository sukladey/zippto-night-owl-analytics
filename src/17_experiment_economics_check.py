
import pandas as pd
import numpy as np
from scipy import stats
from pathlib import Path

DATA = Path("data/processed")
RAW = Path("data/raw/extracted")

users = pd.read_csv(DATA / "experiment_user_metrics.csv")
orders = pd.read_csv(DATA / "orders_clean.csv")
assignments = pd.read_csv(RAW / "experiment_assignment.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

orders["order_date"] = pd.to_datetime(orders["order_date"])

orders = orders[
    (orders["order_date"] >= "2026-09-28")
    & (orders["day_type"] == "Night")
].copy()

refund_summary = (
    refunds.groupby("base_order_id")
    ["refund_net_revenue"].sum()
    .rename("refund_net_revenue")
)

orders = orders.merge(
    refund_summary,
    left_on="order_id",
    right_index=True,
    how="left",
    validate="one_to_one",
)

orders["refund_net_revenue"] = (
    orders["refund_net_revenue"].fillna(0)
)

orders["variable_contribution"] = (
    orders["net_revenue"]
    + orders["refund_net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one",
)

control_users = users[
    users["experiment_group"] == "control"
]

treatment_users = users[
    users["experiment_group"] == "free_delivery"
]

control_contribution = (
    control_users["night_revenue_after_refunds"].to_numpy()
)

treatment_contribution = (
    treatment_users["night_revenue_after_refunds"].to_numpy()
)

control_aov = orders.loc[
    orders["experiment_group"] == "control", "gmv"
].to_numpy()

treatment_aov = orders.loc[
    orders["experiment_group"] == "free_delivery", "gmv"
].to_numpy()

def welch_ci(a, b):
    difference = b.mean() - a.mean()

    se_a = a.var(ddof=1) / len(a)
    se_b = b.var(ddof=1) / len(b)
    se = np.sqrt(se_a + se_b)

    df = (se_a + se_b) ** 2 / (
        se_a ** 2 / (len(a) - 1)
        + se_b ** 2 / (len(b) - 1)
    )

    critical = stats.t.ppf(0.975, df)

    return (
        difference,
        difference - critical * se,
        difference + critical * se,
    )

# Contribution per assigned user
contribution_test = stats.ttest_ind(
    treatment_contribution,
    control_contribution,
    equal_var=False,
)

contribution_diff, contribution_low, contribution_high = (
    welch_ci(control_contribution, treatment_contribution)
)

# AOV per delivered night order
aov_test = stats.ttest_ind(
    treatment_aov,
    control_aov,
    equal_var=False,
)

aov_diff, aov_low, aov_high = welch_ci(
    control_aov, treatment_aov
)

print("\n========== CONTRIBUTION ECONOMICS ==========")

print(
    "Control contribution per assigned user: ₹",
    round(control_contribution.mean(), 2),
)
print(
    "Free-delivery contribution per assigned user: ₹",
    round(treatment_contribution.mean(), 2),
)
print("Difference (₹):", round(contribution_diff, 2))
print(
    "Difference 95% CI:",
    (round(contribution_low, 2), round(contribution_high, 2)),
)
print("Welch p-value:", f"{contribution_test.pvalue:.10g}")

print("\n========== AOV STATISTICAL TEST ==========")

print("Control night AOV: ₹", round(control_aov.mean(), 2))
print("Free-delivery night AOV: ₹", round(treatment_aov.mean(), 2))
print("Difference (₹):", round(aov_diff, 2))
print(
    "Difference 95% CI:",
    (round(aov_low, 2), round(aov_high, 2)),
)
print("Welch p-value:", f"{aov_test.pvalue:.10g}")

print("\n========== CONTRIBUTION PER NIGHT ORDER ==========")

print(
    "Control: ₹",
    round(
        control_users["night_revenue_after_refunds"].sum()
        / control_users["night_orders"].sum(),
        2,
    ),
)

print(
    "Free delivery: ₹",
    round(
        treatment_users["night_revenue_after_refunds"].sum()
        / treatment_users["night_orders"].sum(),
        2,
    ),
)

print("\nECONOMICS VALIDATION COMPLETED.")
