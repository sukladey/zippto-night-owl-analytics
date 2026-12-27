
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

DATA = Path("data/processed")
RAW = Path("data/raw/extracted")

LAUNCH_DATE = "2026-09-28"
BOOTSTRAP_ITERATIONS = 5000
RANDOM_SEED = 42

# --------------------------------------------------
# 1. Load data
# --------------------------------------------------

assignments = pd.read_csv(RAW / "experiment_assignment.csv")
orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"]
)
orders["order_date"] = pd.to_datetime(orders["order_date"])

# Verify assignment integrity
if assignments["customer_id"].duplicated().any():
    raise ValueError("Duplicate customer assignments found.")

if assignments["experiment_group"].isna().any():
    raise ValueError("Missing experiment group found.")

valid_groups = {"control", "free_delivery"}

if set(assignments["experiment_group"].unique()) != valid_groups:
    raise ValueError("Unexpected experiment group labels.")

print("\n========== EXPERIMENT ASSIGNMENT ==========")
print("Assigned users:", len(assignments))
print(assignments["experiment_group"].value_counts().to_string())

# --------------------------------------------------
# 2. Filter post-assignment delivered orders
# --------------------------------------------------

launch_orders = orders[
    orders["order_date"] >= pd.Timestamp(LAUNCH_DATE)
].copy()

# Attribute refunds to original orders
refund_summary = (
    refunds.groupby("base_order_id")
    .agg(
        refund_net_revenue=("refund_net_revenue", "sum")
    )
    .reset_index()
    .rename(columns={"base_order_id": "order_id"})
)

launch_orders = launch_orders.merge(
    refund_summary,
    on="order_id",
    how="left",
    validate="one_to_one",
)

launch_orders["refund_net_revenue"] = (
    launch_orders["refund_net_revenue"].fillna(0)
)

launch_orders["contribution_before_fixed_cost"] = (
    launch_orders["net_revenue"]
    + launch_orders["refund_net_revenue"]
    - launch_orders["rider_cost"]
    - launch_orders["packaging_cost"]
)

# Attach randomized group
launch_orders = launch_orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one",
)

night_orders = launch_orders[
    launch_orders["day_type"] == "Night"
].copy()

# --------------------------------------------------
# 3. Build one row per assigned customer
# --------------------------------------------------

user_metrics = (
    assignments[["customer_id", "experiment_group"]]
    .merge(
        night_orders.groupby("customer_id").agg(
            night_orders=("order_id", "nunique"),
            night_gmv=("gmv", "sum"),
            night_revenue_after_refunds=(
                "contribution_before_fixed_cost",
                "sum",
            ),
        ),
        on="customer_id",
        how="left",
    )
)

user_metrics["night_orders"] = (
    user_metrics["night_orders"].fillna(0).astype(int)
)

user_metrics["night_gmv"] = (
    user_metrics["night_gmv"].fillna(0)
)

user_metrics["night_revenue_after_refunds"] = (
    user_metrics["night_revenue_after_refunds"].fillna(0)
)

user_metrics["night_conversion"] = (
    user_metrics["night_orders"] > 0
).astype(int)

# --------------------------------------------------
# 4. Group-level experiment results
# --------------------------------------------------

group_summary = (
    user_metrics.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        night_converting_users=("night_conversion", "sum"),
        total_night_orders=("night_orders", "sum"),
        total_night_gmv=("night_gmv", "sum"),
        total_variable_contribution=(
            "night_revenue_after_refunds", "sum"
        ),
        average_night_orders_per_user=("night_orders", "mean"),
        average_night_gmv_per_user=("night_gmv", "mean"),
        average_contribution_per_user=(
            "night_revenue_after_refunds", "mean"
        ),
    )
)

group_summary["night_conversion_pct"] = (
    group_summary["night_converting_users"]
    / group_summary["assigned_users"]
    * 100
)

group_summary["average_orders_per_converting_user"] = (
    group_summary["total_night_orders"]
    / group_summary["night_converting_users"]
)

group_summary["night_aov"] = (
    group_summary["total_night_gmv"]
    / group_summary["total_night_orders"]
)

print("\n========== EXPERIMENT GROUP RESULTS ==========")
print(group_summary.round(4).to_string())

# --------------------------------------------------
# 5. Treatment effect and statistical tests
# --------------------------------------------------

control = user_metrics[
    user_metrics["experiment_group"] == "control"
]

treatment = user_metrics[
    user_metrics["experiment_group"] == "free_delivery"
]

control_orders = control["night_orders"].to_numpy()
treatment_orders = treatment["night_orders"].to_numpy()

control_conversion = control["night_conversion"].mean()
treatment_conversion = treatment["night_conversion"].mean()

control_frequency = control_orders.mean()
treatment_frequency = treatment_orders.mean()

conversion_lift_pp = (
    treatment_conversion - control_conversion
) * 100

frequency_lift_pct = (
    (treatment_frequency / control_frequency) - 1
) * 100 if control_frequency else np.nan

# Welch's t-test: night orders per assigned user
frequency_test = stats.ttest_ind(
    treatment_orders,
    control_orders,
    equal_var=False,
)

# Two-proportion z-test: night conversion
n_t = len(treatment)
n_c = len(control)

pooled_conversion = (
    treatment["night_conversion"].sum()
    + control["night_conversion"].sum()
) / (n_t + n_c)

standard_error = np.sqrt(
    pooled_conversion
    * (1 - pooled_conversion)
    * (1 / n_t + 1 / n_c)
)

z_score = (
    treatment_conversion - control_conversion
) / standard_error

conversion_p_value = (
    2 * stats.norm.sf(abs(z_score))
)

# Approximate 95% CI for conversion difference
conversion_se = np.sqrt(
    treatment_conversion * (1 - treatment_conversion) / n_t
    + control_conversion * (1 - control_conversion) / n_c
)

conversion_ci = (
    conversion_lift_pp - 1.96 * conversion_se * 100,
    conversion_lift_pp + 1.96 * conversion_se * 100,
)

# Bootstrap 95% CI for frequency difference
rng = np.random.default_rng(RANDOM_SEED)

bootstrap_differences = np.empty(BOOTSTRAP_ITERATIONS)

for i in range(BOOTSTRAP_ITERATIONS):
    sampled_treatment = rng.choice(
        treatment_orders, size=n_t, replace=True
    )
    sampled_control = rng.choice(
        control_orders, size=n_c, replace=True
    )

    bootstrap_differences[i] = (
        sampled_treatment.mean() - sampled_control.mean()
    )

frequency_ci = np.percentile(
    bootstrap_differences, [2.5, 97.5]
)

print("\n========== TREATMENT EFFECT ==========")
print("Night conversion lift (percentage points):",
      round(conversion_lift_pp, 4))
print("Night orders/user lift (%):",
      round(frequency_lift_pct, 4))
print("Night orders/user absolute difference:",
      round(treatment_frequency - control_frequency, 6))

print("\n========== STATISTICAL SIGNIFICANCE ==========")
print("Conversion z-score:", round(z_score, 4))
print("Conversion p-value:", f"{conversion_p_value:.8f}")
print("Conversion 95% CI (percentage points):",
      tuple(round(x, 4) for x in conversion_ci))

print("Frequency Welch t-statistic:",
      round(frequency_test.statistic, 4))
print("Frequency p-value:",
      f"{frequency_test.pvalue:.8f}")
print("Frequency 95% bootstrap CI:",
      tuple(round(x, 6) for x in frequency_ci))

# --------------------------------------------------
# 6. Weekly novelty-effect analysis
# --------------------------------------------------

weekly_orders = night_orders.copy()

weekly_orders["week_start"] = (
    weekly_orders["order_date"]
    - pd.to_timedelta(
        weekly_orders["order_date"].dt.weekday,
        unit="D",
    )
)

weekly_counts = (
    weekly_orders.groupby(
        ["experiment_group", "week_start"]
    )
    .agg(
        weekly_night_orders=("order_id", "nunique"),
        weekly_night_gmv=("gmv", "sum"),
    )
    .reset_index()
)

# All assigned users remain in the weekly denominator
weekly = (
    weekly_counts.pivot(
        index="week_start",
        columns="experiment_group",
        values="weekly_night_orders",
    )
    .fillna(0)
)

weekly["control_orders_per_user"] = (
    weekly["control"] / n_c
)

weekly["free_delivery_orders_per_user"] = (
    weekly["free_delivery"] / n_t
)

weekly["treatment_lift_pct"] = (
    (
        weekly["free_delivery_orders_per_user"]
        / weekly["control_orders_per_user"]
    ) - 1
) * 100

print("\n========== WEEKLY NOVELTY ANALYSIS ==========")
print(weekly.round(5).to_string())

# --------------------------------------------------
# 7. Save outputs without overwriting
# --------------------------------------------------

group_file = DATA / "experiment_group_results.csv"
user_file = DATA / "experiment_user_metrics.csv"
weekly_file = DATA / "experiment_weekly_results.csv"

outputs = [group_file, user_file, weekly_file]

existing = [str(p) for p in outputs if p.exists()]

if existing:
    raise FileExistsError(
        "Existing output files found. Nothing was overwritten:\n"
        + "\n".join(existing)
    )

group_summary.to_csv(group_file)
user_metrics.to_csv(user_file, index=False)
weekly.to_csv(weekly_file)

print("\nSaved:", group_file)
print("Saved:", user_file)
print("Saved:", weekly_file)

print("\nEXPERIMENT ANALYSIS COMPLETED.")
