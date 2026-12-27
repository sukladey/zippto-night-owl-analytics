
import pandas as pd
import json
from pathlib import Path

RAW = Path("data/raw/extracted")

orders = pd.read_csv(RAW / "orders.csv")
stores = pd.read_csv(RAW / "stores.csv")
customers = pd.read_csv(RAW / "customers.csv")
riders = pd.read_csv(RAW / "riders.csv")
costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
    cost_sheet = json.load(f)

print("\n========== STORE MASTER ==========")
print("Rows:", len(stores))
print(stores.to_string(index=False))
print("Duplicate store IDs:", stores["store_id"].duplicated().sum())

print("\n========== ORDER-STORE VALIDATION ==========")
store_check = orders.merge(
    stores[["store_id", "city", "night_enabled"]],
    on="store_id",
    how="left",
    suffixes=("_order", "_master"),
    indicator=True,
)

print("Unmatched store IDs:", (store_check["_merge"] == "left_only").sum())
print("Order/master city mismatches:",
      (store_check["city_order"].str.strip().str.lower()
       != store_check["city_master"].str.strip().str.lower()).sum())

print("\n========== NIGHT-ENABLED STORES ==========")
print(stores.groupby("city")["night_enabled"].agg(
    total_stores="count",
    night_enabled="sum"
).to_string())

print("\n========== CUSTOMER AND RIDER MASTER ==========")
print("Customers:", len(customers))
print("Unique customer IDs:", customers["customer_id"].nunique())
print("Riders:", len(riders))
print("Unique rider IDs:", riders["rider_id"].nunique())
print("Unmatched customer IDs:",
      (~orders["customer_id"].isin(customers["customer_id"])).sum())
print("Unmatched rider IDs:",
      (~orders["rider_id"].isin(riders["rider_id"])).sum())

print("\n========== REFUND AUDIT ==========")
refunds = orders[orders["status"].eq("REFUNDED")].copy()
delivered = orders[orders["status"].eq("DELIVERED")].copy()

print("Refund rows:", len(refunds))
print("Unique refund order IDs:", refunds["order_id"].nunique())
print("Refund GMV sum:", refunds["gmv"].sum())
print("Negative refund GMV rows:", refunds["gmv"].lt(0).sum())
print("Refund IDs also in delivered IDs:",
      refunds["order_id"].isin(delivered["order_id"]).sum())

print("\n========== RIDER COST BY HOUR ==========")
print(costs.to_string(index=False))
print("Cost hours:", sorted(costs["hour"].unique().tolist()))

print("\n========== COST ASSUMPTIONS ==========")
print(json.dumps(cost_sheet, indent=2))

print("\n========== DIMENSION AUDIT COMPLETE ==========")
