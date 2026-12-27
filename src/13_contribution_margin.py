
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_STORES = 16
NIGHT_STORES_PER_CITY = 4
NIGHT_STORE_COST = 2300.0

# --------------------------------------------------
# 1. Filter delivered orders since launch
# --------------------------------------------------

orders["order_date"] = pd.to_datetime(orders["order_date"])

launch_orders = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

# --------------------------------------------------
# 2. Attach refunds to their original delivered order
# --------------------------------------------------

refund_summary = (
    refunds.groupby("base_order_id")
    .agg(
        refund_gmv=("gmv", "sum"),
        refund_net_revenue=("refund_net_revenue", "sum"),
        refund_rows=("order_id", "count"),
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

launch_orders["refund_gmv"] = (
    launch_orders["refund_gmv"].fillna(0)
)

launch_orders["refund_net_revenue"] = (
    launch_orders["refund_net_revenue"].fillna(0)
)

launch_orders["refund_rows"] = (
    launch_orders["refund_rows"].fillna(0)
)

# --------------------------------------------------
# 3. Calculate variable contribution
# --------------------------------------------------

launch_orders["revenue_after_refunds"] = (
    launch_orders["net_revenue"]
    + launch_orders["refund_net_revenue"]
)

launch_orders["variable_cost"] = (
    launch_orders["rider_cost"]
    + launch_orders["packaging_cost"]
)

launch_orders["contribution_before_fixed_cost"] = (
    launch_orders["revenue_after_refunds"]
    - launch_orders["variable_cost"]
)

# --------------------------------------------------
# 4. Calculate all calendar nights since launch
# --------------------------------------------------

last_date = launch_orders["order_date"].max().normalize()

calendar_nights = len(
    pd.date_range(
        start=LAUNCH_DATE,
        end=last_date,
        freq="D",
    )
)

total_night_store_cost = (
    NIGHT_STORES
    * NIGHT_STORE_COST
    * calendar_nights
)

city_night_store_cost = (
    NIGHT_STORES_PER_CITY
    * NIGHT_STORE_COST
    * calendar_nights
)

print("\n========== FIXED NIGHT STORE COST ==========")
print("Launch date:", LAUNCH_DATE.date())
print("Last data date:", last_date.date())
print("Calendar nights:", calendar_nights)
print("Night-enabled stores:", NIGHT_STORES)
print("Cost per store per night: ₹", NIGHT_STORE_COST)
print("Total fixed night cost: ₹", round(total_night_store_cost, 2))
print("Fixed cost per city: ₹", round(city_night_store_cost, 2))

# --------------------------------------------------
# 5. Contribution margin by Night / Day
# --------------------------------------------------

summary = (
    launch_orders.groupby("day_type")
    .agg(
        delivered_orders=("order_id", "nunique"),
        gross_gmv=("gmv", "sum"),
        refund_gmv=("refund_gmv", "sum"),
        net_revenue_after_refunds=(
            "revenue_after_refunds", "sum"
        ),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        contribution_before_fixed_cost=(
            "contribution_before_fixed_cost", "sum"
        ),
    )
)

summary = summary.reindex(["Night", "Day"])

summary["fixed_night_store_cost"] = 0.0
summary.loc["Night", "fixed_night_store_cost"] = (
    total_night_store_cost
)

summary["total_contribution"] = (
    summary["contribution_before_fixed_cost"]
    - summary["fixed_night_store_cost"]
)

summary["contribution_per_order"] = (
    summary["total_contribution"]
    / summary["delivered_orders"]
)

# --------------------------------------------------
# 6. City-level night contribution
# --------------------------------------------------

night_orders = launch_orders[
    launch_orders["day_type"] == "Night"
].copy()

city_summary = (
    night_orders.groupby("city")
    .agg(
        night_orders=("order_id", "nunique"),
        gross_gmv=("gmv", "sum"),
        refund_gmv=("refund_gmv", "sum"),
        net_revenue_after_refunds=(
            "revenue_after_refunds", "sum"
        ),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        contribution_before_fixed_cost=(
            "contribution_before_fixed_cost", "sum"
        ),
    )
)

city_summary["fixed_night_store_cost"] = city_night_store_cost

city_summary["total_contribution"] = (
    city_summary["contribution_before_fixed_cost"]
    - city_summary["fixed_night_store_cost"]
)

city_summary["contribution_per_night_order"] = (
    city_summary["total_contribution"]
    / city_summary["night_orders"]
)

city_summary = city_summary.sort_values(
    "contribution_per_night_order"
)

# --------------------------------------------------
# 7. Print results
# --------------------------------------------------

print("\n========== QUESTION 6: CONTRIBUTION BY DAY TYPE ==========")
print(summary.round(2).to_string())

print("\n========== QUESTION 7: CITY NIGHT CONTRIBUTION ==========")
print(city_summary.round(2).to_string())

print("\n========== RECONCILIATION ==========")
print("Launch delivered orders:", len(launch_orders))
print(
    "Night orders:",
    int(summary.loc["Night", "delivered_orders"])
)
print(
    "Day orders:",
    int(summary.loc["Day", "delivered_orders"])
)
print(
    "Refund rows linked to launch orders:",
    int(launch_orders["refund_rows"].sum())
)
print(
    "Total contribution:",
    round(summary["total_contribution"].sum(), 2)
)

# --------------------------------------------------
# 8. Save without overwriting existing files
# --------------------------------------------------

summary_file = DATA / "contribution_margin_by_day_type.csv"
city_file = DATA / "city_night_contribution.csv"

if summary_file.exists() or city_file.exists():
    raise FileExistsError(
        "One or both output files already exist. "
        "Nothing was overwritten."
    )

summary.to_csv(summary_file)
city_summary.to_csv(city_file)

print("\nSaved:", summary_file)
print("Saved:", city_file)
print("\nCONTRIBUTION MARGIN ANALYSIS COMPLETED.")
