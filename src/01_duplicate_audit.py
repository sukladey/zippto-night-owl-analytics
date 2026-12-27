
import pandas as pd
from pathlib import Path

RAW = Path("data/raw/extracted")
orders = pd.read_csv(RAW / "orders.csv")

print("Loaded rows:", len(orders))

# Parse both source systems into UTC first.
legacy = orders["source_system"].eq("legacy_pos")
app = ~legacy

timestamps_utc = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, UTC]",
)

timestamps_utc.loc[legacy] = pd.to_datetime(
    orders.loc[legacy, "created_at"],
    utc=True,
    errors="coerce",
)

# App timestamps are naive IST, so localize to IST,
# then convert to UTC for consistent comparison.
timestamps_utc.loc[app] = (
    pd.to_datetime(
        orders.loc[app, "created_at"],
        errors="coerce",
    )
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

orders["created_at_ist_audit"] = timestamps_utc.dt.tz_convert(
    "Asia/Kolkata"
)

print("Timestamp normalization complete.")
print("Unparseable timestamps:", int(timestamps_utc.isna().sum()))

duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

business_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "created_at_ist_audit",
]

conflicts = duplicates.groupby("order_id")[business_columns].nunique(
    dropna=False
)

conflict_mask = conflicts.gt(1).any(axis=1)
conflicting_ids = conflicts.index[conflict_mask]

print("\n========== NORMALIZED DUPLICATE AUDIT ==========")
print("Duplicate order IDs:", len(conflicts))
print("Conflicting duplicate IDs:", len(conflicting_ids))
print("Consistent duplicate IDs:", int((~conflict_mask).sum()))

print("\nConflicts by field:")
print(
    conflicts.gt(1).sum()
    .sort_values(ascending=False)
    .to_string()
)

print("\n========== EXAMPLE CONFLICTS ==========")

if len(conflicting_ids):
    examples = duplicates[
        duplicates["order_id"].isin(conflicting_ids[:8])
    ].sort_values("order_id")

    columns = [
        "order_id", "customer_id", "store_id", "rider_id",
        "created_at", "created_at_ist_audit", "source_system",
        "status", "gmv", "discount", "delivery_fee",
        "promised_minutes", "delivered_minutes", "is_test",
    ]

    print(examples[columns].to_string(index=False))
else:
    print("No business-field conflicts remain.")

print("\n========== AUDIT COMPLETE ==========")
