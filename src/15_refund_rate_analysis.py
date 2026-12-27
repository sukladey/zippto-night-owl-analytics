
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

LAUNCH_DATE = "2026-09-28"

orders["order_date"] = pd.to_datetime(orders["order_date"])

launch_orders = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

refund_summary = (
    refunds.groupby("base_order_id")
    .agg(
        refunded_gmv=("gmv", "sum"),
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

launch_orders["refunded_gmv"] = (
    launch_orders["refunded_gmv"].fillna(0)
)

result = (
    launch_orders.groupby("day_type")
    .agg(
        delivered_orders=("order_id", "nunique"),
        delivered_gmv=("gmv", "sum"),
        refunded_gmv=("refunded_gmv", "sum"),
    )
)

result = result.reindex(["Night", "Day"])

result["refund_rate_pct"] = (
    result["refunded_gmv"].abs()
    / result["delivered_gmv"]
    * 100
)

print("\n========== QUESTION 9: REFUND RATE ==========")
print(result.round(2).to_string())

print("\n========== REFUND RATE COMPARISON ==========")

night_rate = result.loc["Night", "refund_rate_pct"]
day_rate = result.loc["Day", "refund_rate_pct"]

print("Night refund rate:", round(night_rate, 2), "%")
print("Day refund rate:", round(day_rate, 2), "%")
print(
    "Difference (percentage points):",
    round(night_rate - day_rate, 2)
)

output = DATA / "refund_rate_analysis.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. Nothing was overwritten."
    )

result.to_csv(output)

print("\nSaved:", output)
print("REFUND RATE ANALYSIS COMPLETED.")
