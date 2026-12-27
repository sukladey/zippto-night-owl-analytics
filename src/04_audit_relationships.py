
import pandas as pd
from pathlib import Path

RAW = Path("data/raw/extracted")

orders = pd.read_csv(RAW / "orders.csv")
customers = pd.read_csv(RAW / "customers.csv")

# Identify orders without a customer-master match
unmatched = orders[
    ~orders["customer_id"].isin(customers["customer_id"])
].copy()

print("\n========== UNMATCHED CUSTOMER AUDIT ==========")
print("Unmatched rows:", len(unmatched))
print("Unique unmatched customer IDs:", unmatched["customer_id"].nunique())
print("\nTest flag:")
print(unmatched["is_test"].value_counts(dropna=False).to_string())
print("\nStatus:")
print(unmatched["status"].value_counts(dropna=False).to_string())
print("\nTest flag × status:")
print(pd.crosstab(unmatched["is_test"], unmatched["status"]).to_string())

print("\nSample unmatched rows:")
print(
    unmatched[
        ["order_id", "customer_id", "store_id", "status", "is_test"]
    ].head(10).to_string(index=False)
)

# Compare refund IDs with delivered IDs
refunds = orders[orders["status"].eq("REFUNDED")].copy()
delivered = orders[orders["status"].eq("DELIVERED")].copy()

refund_ids = set(refunds["order_id"].dropna())
delivered_ids = set(delivered["order_id"].dropna())

print("\n========== REFUND ID RELATIONSHIP ==========")
print("Refund unique IDs:", len(refund_ids))
print("Delivered unique IDs:", len(delivered_ids))
print("Direct overlap:", len(refund_ids & delivered_ids))

print("\nRefund ID examples:")
print(refunds["order_id"].head(15).to_list())

print("\nDelivered ID examples:")
print(delivered["order_id"].head(15).to_list())

# Check whether IDs share a recognizable prefix or suffix
print("\nRefund ID string lengths:")
print(refunds["order_id"].astype(str).str.len().value_counts().sort_index().to_string())

print("\nDelivered ID string lengths:")
print(delivered["order_id"].astype(str).str.len().value_counts().sort_index().to_string())

print("\n========== REFUND FIELD PROFILE ==========")
print(
    refunds[
        ["customer_id", "store_id", "rider_id", "city",
         "gmv", "discount", "delivery_fee"]
    ].head(10).to_string(index=False)
)

print("\n========== RELATIONSHIP AUDIT COMPLETE ==========")
