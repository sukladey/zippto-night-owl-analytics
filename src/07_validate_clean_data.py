
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

print("\n========== FINAL ROW COUNTS ==========")
print("Delivered orders:", len(orders))
print("Refund records:", len(refunds))

print("\n========== DUPLICATE VALIDATION ==========")
print("Duplicate delivered IDs:", orders["order_id"].duplicated().sum())
print("Duplicate refund IDs:", refunds["order_id"].duplicated().sum())

print("\n========== STATUS AND TEST VALIDATION ==========")
print("Delivered statuses:", orders["status"].value_counts().to_dict())
print("Refund statuses:", refunds["status"].value_counts().to_dict())
print("Test orders remaining:", orders["is_test"].sum())

print("\n========== CITY VALIDATION ==========")
print(orders["city"].value_counts().to_string())
print("Missing cities:", orders["city"].isna().sum())

print("\n========== DATE AND TIME VALIDATION ==========")
print("Date range:", orders["order_date"].min(), "to", orders["order_date"].max())
print("Hour range:", orders["order_hour"].min(), "to", orders["order_hour"].max())
print("Night orders:", orders["day_type"].eq("Night").sum())
print("Day orders:", orders["day_type"].eq("Day").sum())
print("Invalid day types:", (~orders["day_type"].isin(["Night", "Day"])).sum())

print("\n========== DELIVERY VALIDATION ==========")
print("Missing delivery durations:", orders["delivered_minutes"].isna().sum())
print("Missing on-time flags:", orders["is_on_time"].isna().sum())
print("On-time rate (%):",
      round(orders["is_on_time"].mean() * 100, 2))

print("\n========== FINANCIAL VALIDATION ==========")
print("Delivered GMV:", round(orders["gmv"].sum(), 2))
print("Delivered discounts:", round(orders["discount"].sum(), 2))
print("Delivered delivery fees:", round(orders["delivery_fee"].sum(), 2))
print("Delivered net revenue:", round(orders["net_revenue"].sum(), 2))
print("Refund GMV:", round(refunds["gmv"].sum(), 2))
print("Refund net revenue:", round(refunds["refund_net_revenue"].sum(), 2))

print("\n========== REFUND LINK VALIDATION ==========")
delivered_ids = set(orders["order_id"])
refund_base_ids = set(refunds["base_order_id"])
print("Refunds linked to retained delivered orders:",
      len(refund_base_ids & delivered_ids))
print("Unlinked refund IDs:", len(refund_base_ids - delivered_ids))

print("\n========== HOURLY RIDER COST VALIDATION ==========")
print("Missing rider costs:", orders["rider_cost"].isna().sum())
print("Rider cost values:", sorted(orders["rider_cost"].unique()))

print("\n========== FINAL VALIDATION COMPLETE ==========")
