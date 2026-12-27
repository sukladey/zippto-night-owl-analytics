
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")

orders["order_date"] = pd.to_datetime(orders["order_date"])

# Dataset weeks run Monday through Sunday.
orders["week_start"] = (
    orders["order_date"]
    - pd.to_timedelta(orders["order_date"].dt.weekday, unit="D")
)

weekly = (
    orders.groupby("week_start")
    .agg(
        delivered_orders=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        night_orders=("day_type", lambda x: (x == "Night").sum()),
        day_orders=("day_type", lambda x: (x == "Day").sum()),
    )
    .reset_index()
)

weekly["week_end"] = (
    weekly["week_start"] + pd.Timedelta(days=6)
)

weekly["night_share_pct"] = (
    weekly["night_orders"] / weekly["delivered_orders"] * 100
).round(2)

weekly["gmv"] = weekly["gmv"].round(2)

print("\n========== QUESTION 1: WEEKLY DELIVERED ORDERS ==========")
print(
    weekly[
        [
            "week_start",
            "week_end",
            "delivered_orders",
            "night_orders",
            "day_orders",
            "night_share_pct",
            "gmv",
        ]
    ].to_string(index=False)
)

print("\n========== RECONCILIATION ==========")
print("Number of weeks:", len(weekly))
print("Weekly delivered total:", weekly["delivered_orders"].sum())
print("Cleaned delivered total:", len(orders))
print("Weekly night total:", weekly["night_orders"].sum())
print("Weekly day total:", weekly["day_orders"].sum())

if len(weekly) != 16:
    raise ValueError("Expected exactly 16 weeks.")

if weekly["delivered_orders"].sum() != len(orders):
    raise ValueError("Weekly totals do not reconcile.")

# Save a new analysis output without overwriting.
output = DATA / "weekly_order_analysis.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. No file was overwritten."
    )

weekly.to_csv(output, index=False)

print("\nSaved:", output)
print("WEEKLY ANALYSIS COMPLETED.")
