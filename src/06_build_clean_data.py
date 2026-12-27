
import json
from pathlib import Path

import pandas as pd


RAW = Path("data/raw/extracted")
OUT = Path("data/processed")

OUTPUT_FILES = [
    OUT / "orders_clean.csv",
    OUT / "refunds_clean.csv",
    OUT / "cleaning_summary.txt",
]

# Never overwrite existing outputs.
existing = [str(path) for path in OUTPUT_FILES if path.exists()]
if existing:
    raise FileExistsError(
        "These output files already exist. Nothing was overwritten:\n"
        + "\n".join(existing)
    )

OUT.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. Load source data
# --------------------------------------------------

orders = pd.read_csv(RAW / "orders.csv")
stores = pd.read_csv(RAW / "stores.csv")

with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
    cost_sheet = json.load(f)

raw_count = len(orders)

print("Raw order rows:", raw_count)

# --------------------------------------------------
# 2. Normalize timestamps to IST
# --------------------------------------------------

legacy = orders["source_system"].eq("legacy_pos")
app = orders["source_system"].eq("app")

if not (legacy | app).all():
    raise ValueError("Unexpected source_system values found.")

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

timestamps_utc.loc[app] = (
    pd.to_datetime(
        orders.loc[app, "created_at"],
        errors="coerce",
    )
    .dt.tz_localize(
        "Asia/Kolkata",
        ambiguous="NaT",
        nonexistent="NaT",
    )
    .dt.tz_convert("UTC")
)

if timestamps_utc.isna().any():
    raise ValueError(
        f"Unparseable timestamps: {timestamps_utc.isna().sum()}"
    )

orders["created_at_ist"] = timestamps_utc.dt.tz_convert(
    "Asia/Kolkata"
)

orders["order_date"] = orders["created_at_ist"].dt.strftime(
    "%Y-%m-%d"
)

orders["order_hour"] = orders["created_at_ist"].dt.hour

orders["day_type"] = orders["order_hour"].map(
    lambda hour: "Night" if hour < 4 else "Day"
)

# --------------------------------------------------
# 3. Standardize city using the store master
# --------------------------------------------------

orders["city_original"] = orders["city"]

orders = orders.merge(
    stores[["store_id", "city", "night_enabled"]].rename(
        columns={"city": "canonical_city"}
    ),
    on="store_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)

unmatched_stores = int(orders["_merge"].eq("left_only").sum())

if unmatched_stores:
    raise ValueError(
        f"{unmatched_stores} orders have unmatched store IDs."
    )

city_mismatches = int(
    orders["city_original"].str.strip().str.lower().ne(
        orders["canonical_city"].str.strip().str.lower()
    ).sum()
)

orders["city"] = orders["canonical_city"]

orders = orders.drop(
    columns=["canonical_city", "_merge"]
)

# --------------------------------------------------
# 4. Validate duplicate order records
# --------------------------------------------------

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
    "created_at_ist",
]

duplicate_profile = (
    orders[
        orders["order_id"].duplicated(keep=False)
    ]
    .groupby("order_id")[business_columns]
    .nunique(dropna=False)
)

conflicting_ids = duplicate_profile.index[
    duplicate_profile.gt(1).any(axis=1)
]

if len(conflicting_ids):
    raise ValueError(
        f"{len(conflicting_ids)} duplicate order IDs have conflicting "
        "business fields. Review before cleaning."
    )

duplicate_extra_rows = raw_count - orders["order_id"].nunique()

duplicate_id_rows = int(
    orders["order_id"].duplicated(keep=False).sum()
)

orders = orders.drop_duplicates(
    subset="order_id",
    keep="first",
).copy()

# --------------------------------------------------
# 5. Remove test orders
# --------------------------------------------------

test_rows = int(orders["is_test"].eq(True).sum())

orders = orders.loc[
    ~orders["is_test"].eq(True)
].copy()

# --------------------------------------------------
# 6. Separate delivered, refunded and cancelled rows
# --------------------------------------------------

cancelled_rows = int(orders["status"].eq("CANCELLED").sum())

delivered = orders.loc[
    orders["status"].eq("DELIVERED")
].copy()

refunds = orders.loc[
    orders["status"].eq("REFUNDED")
].copy()

unexpected_status = ~orders["status"].isin(
    ["DELIVERED", "REFUNDED", "CANCELLED"]
)

if unexpected_status.any():
    raise ValueError("Unexpected order statuses found.")

# --------------------------------------------------
# 7. Deduplicate refund records
# --------------------------------------------------

refund_duplicate_extra = (
    len(refunds) - refunds["order_id"].nunique()
)

refund_duplicate_profile = (
    refunds[
        refunds["order_id"].duplicated(keep=False)
    ]
    .groupby("order_id")[
        [
            "customer_id",
            "store_id",
            "gmv",
            "discount",
            "delivery_fee",
            "created_at_ist",
        ]
    ]
    .nunique(dropna=False)
)

if len(refund_duplicate_profile):
    refund_conflicts = refund_duplicate_profile.gt(1).any(axis=1)

    if refund_conflicts.any():
        raise ValueError(
            "Conflicting duplicate refund records found."
        )

refunds = refunds.drop_duplicates(
    subset="order_id",
    keep="first",
).copy()

# --------------------------------------------------
# 8. Verify refund-to-delivered-order relationships
# --------------------------------------------------

refunds["base_order_id"] = refunds["order_id"].str.replace(
    r"-R$",
    "",
    regex=True,
)

delivered_ids = set(delivered["order_id"])

refunds["refund_link_valid"] = (
    refunds["base_order_id"].isin(delivered_ids)
)

unmatched_refunds = int(
    (~refunds["refund_link_valid"]).sum()
)

if unmatched_refunds:
    raise ValueError(
        f"{unmatched_refunds} refunds do not link to delivered orders."
    )

# --------------------------------------------------
# 9. Create analysis columns
# --------------------------------------------------

delivered["is_on_time"] = pd.Series(
    pd.NA,
    index=delivered.index,
    dtype="boolean",
)

valid_duration = (
    delivered["delivered_minutes"].notna()
    & delivered["promised_minutes"].notna()
)

delivered.loc[valid_duration, "is_on_time"] = (
    delivered.loc[valid_duration, "delivered_minutes"]
    <= delivered.loc[valid_duration, "promised_minutes"]
)

margin_rate = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]

delivered["net_revenue"] = (
    margin_rate * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

delivered["rider_cost"] = (
    delivered["order_hour"].map(
        pd.read_csv(RAW / "cost_rider_by_hour.csv")
        .set_index("hour")["rider_cost_per_order"]
    )
)

if delivered["rider_cost"].isna().any():
    raise ValueError("Missing hourly rider cost for delivered orders.")

delivered["packaging_cost"] = packaging_cost

# Refunds remain separate negative revenue adjustments.
refunds["refund_net_revenue"] = (
    margin_rate * (refunds["gmv"] - refunds["discount"])
    + refunds["delivery_fee"]
)

# --------------------------------------------------
# 10. Final validation
# --------------------------------------------------

if delivered["order_id"].duplicated().any():
    raise ValueError("Duplicate delivered order IDs remain.")

if refunds["order_id"].duplicated().any():
    raise ValueError("Duplicate refund IDs remain.")

if not delivered["status"].eq("DELIVERED").all():
    raise ValueError("Non-delivered rows found in orders_clean.")

if not refunds["status"].eq("REFUNDED").all():
    raise ValueError("Non-refund rows found in refunds_clean.")

# --------------------------------------------------
# 11. Save outputs
# --------------------------------------------------

delivered.to_csv(
    OUTPUT_FILES[0],
    index=False,
)

refunds.to_csv(
    OUTPUT_FILES[1],
    index=False,
)

summary = f"""
ZIPPTO NIGHT OWL — DATA CLEANING SUMMARY
========================================

Raw order rows: {raw_count}

Timestamp normalization:
  Legacy POS UTC rows: {int(legacy.sum())}
  App local IST rows: {int(app.sum())}
  Unparseable timestamps: 0

City standardization:
  Order/store city mismatches corrected: {city_mismatches}
  Unmatched store IDs: {unmatched_stores}

Duplicate handling:
  Extra duplicate order rows removed: {duplicate_extra_rows}
  Rows belonging to duplicate IDs: {duplicate_id_rows}
  Conflicting duplicate IDs: 0
  Duplicate refund rows removed: {refund_duplicate_extra}

Test data:
  Test rows removed: {test_rows}

Cancelled rows excluded: {cancelled_rows}

Final datasets:
  Delivered orders: {len(delivered)}
  Unique refund records: {len(refunds)}
  Unmatched refund links: {unmatched_refunds}

Delivered orders with missing delivery duration:
  {int(delivered["delivered_minutes"].isna().sum())}

Refund GMV: {refunds["gmv"].sum():.2f}

Files:
  data/processed/orders_clean.csv
  data/processed/refunds_clean.csv
"""

OUTPUT_FILES[2].write_text(
    summary,
    encoding="utf-8",
)

print(summary)
print("CLEANING PIPELINE COMPLETED SUCCESSFULLY.")
