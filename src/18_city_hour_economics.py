
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

LAUNCH_DATE = "2026-09-28"

orders["order_date"] = pd.to_datetime(orders["order_date"])

orders = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

# Attribute refunds to original orders
refund_summary = (
    refunds.groupby("base_order_id")
    .agg(
        refund_net_revenue=("refund_net_revenue", "sum"),
        refund_gmv=("gmv", "sum"),
    )
    .reset_index()
    .rename(columns={"base_order_id": "order_id"})
)

orders = orders.merge(
    refund_summary,
    on="order_id",
    how="left",
    validate="one_to_one",
)

orders["refund_net_revenue"] = (
    orders["refund_net_revenue"].fillna(0)
)

orders["refund_gmv"] = (
    orders["refund_gmv"].fillna(0)
)

orders["revenue_after_refunds"] = (
    orders["net_revenue"]
    + orders["refund_net_revenue"]
)

orders["variable_cost"] = (
    orders["rider_cost"]
    + orders["packaging_cost"]
)

orders["variable_contribution"] = (
    orders["revenue_after_refunds"]
    - orders["variable_cost"]
)

# City x hour economics
hourly = (
    orders.groupby(["city", "order_hour"])
    .agg(
        delivered_orders=("order_id", "nunique"),
        gross_gmv=("gmv", "sum"),
        refund_gmv=("refund_gmv", "sum"),
        revenue_after_refunds=("revenue_after_refunds", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_contribution=("variable_contribution", "sum"),
    )
    .reset_index()
)

hourly["variable_contribution_per_order"] = (
    hourly["variable_contribution"]
    / hourly["delivered_orders"]
)

hourly["day_type"] = hourly["order_hour"].apply(
    lambda hour: "Night" if hour < 4 else "Day"
)

hourly = hourly.sort_values(["city", "order_hour"])

print("\n========== CITY x HOUR ECONOMICS ==========")
print(hourly.round(2).to_string(index=False))

# Night-only summary by city
night_city = (
    hourly[hourly["day_type"] == "Night"]
    .groupby("city")
    .agg(
        night_orders=("delivered_orders", "sum"),
        night_variable_contribution=("variable_contribution", "sum"),
    )
)

night_city["fixed_night_store_cost"] = 515200.0

night_city["total_night_contribution"] = (
    night_city["night_variable_contribution"]
    - night_city["fixed_night_store_cost"]
)

night_city["contribution_per_night_order"] = (
    night_city["total_night_contribution"]
    / night_city["night_orders"]
)

print("\n========== NIGHT CITY PROFITABILITY ==========")
print(night_city.round(2).to_string())

# Save without overwriting
hourly_file = DATA / "city_hour_economics.csv"
night_file = DATA / "night_city_economics.csv"

if hourly_file.exists() or night_file.exists():
    raise FileExistsError(
        "An output file already exists. Nothing was overwritten."
    )

hourly.to_csv(hourly_file, index=False)
night_city.to_csv(night_file)

print("\nSaved:", hourly_file)
print("Saved:", night_file)
print("\nCITY-HOUR ECONOMICS COMPLETED.")
