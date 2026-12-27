
import pandas as pd
from pathlib import Path

RAW = Path("data/raw/extracted")

orders = pd.read_csv(RAW / "orders.csv")

refunds = orders[orders["status"].eq("REFUNDED")].copy()
delivered = orders[orders["status"].eq("DELIVERED")].copy()

# Remove the refund suffix to recover the original order ID
refunds["base_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# One canonical delivered record per order ID
delivered_unique = delivered.drop_duplicates("order_id").copy()

delivered_lookup = delivered_unique[
    ["order_id", "customer_id", "store_id", "gmv"]
].rename(columns={
    "order_id": "base_order_id",
    "customer_id": "original_customer_id",
    "store_id": "original_store_id",
    "gmv": "original_gmv",
})

linked = refunds.merge(
    delivered_lookup,
    on="base_order_id",
    how="left",
    indicator=True,
)

print("\n========== REFUND LINK VALIDATION ==========")
print("Refund rows:", len(refunds))
print("Unique refund IDs:", refunds["order_id"].nunique())
print("Unique base order IDs:", refunds["base_order_id"].nunique())
print("Matched refund rows:", linked["_merge"].eq("both").sum())
print("Unmatched refund rows:", linked["_merge"].eq("left_only").sum())
print("Unique matched original orders:",
      linked.loc[linked["_merge"].eq("both"), "base_order_id"].nunique())

matched = linked[linked["_merge"].eq("both")].copy()

print("\n========== CUSTOMER / STORE CONSISTENCY ==========")
print(
    "Customer mismatches:",
    matched["customer_id"].ne(matched["original_customer_id"]).sum()
)
print(
    "Store mismatches:",
    matched["store_id"].ne(matched["original_store_id"]).sum()
)

print("\n========== REFUND AMOUNT CHECK ==========")
print("Refund GMV total:", round(refunds["gmv"].sum(), 2))
print("Refund GMV minimum:", refunds["gmv"].min())
print("Refund GMV maximum:", refunds["gmv"].max())
print("Refunds with nonzero discount:",
      refunds["discount"].ne(0).sum())
print("Refunds with nonzero delivery fee:",
      refunds["delivery_fee"].ne(0).sum())

print("\n========== DUPLICATE REFUND CHECK ==========")
print("Exact duplicate refund rows:",
      int(refunds.duplicated().sum()))
print("Duplicate refund IDs:",
      int(refunds["order_id"].duplicated().sum()))

print("\n========== UNMATCHED EXAMPLES ==========")
print(
    linked.loc[linked["_merge"].eq("left_only"),
               ["order_id", "base_order_id"]]
    .drop_duplicates()
    .head(10)
    .to_string(index=False)
)

print("\n========== REFUND LINK AUDIT COMPLETE ==========")
