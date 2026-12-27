
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds_clean.csv")

LAUNCH_DATE = "2026-09-28"

# Delivered orders since launch
delivered = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

# Attribute refunds to the original delivered order
refund_lookup = delivered[
    ["order_id", "city", "order_date"]
].rename(columns={
    "order_id": "base_order_id",
    "city": "original_city",
    "order_date": "original_order_date",
})

refunds = refunds.merge(
    refund_lookup,
    on="base_order_id",
    how="inner",
    validate="one_to_one",
)

refunds["city"] = refunds["original_city"]

# Calculate delivered and refunded GMV by city
delivered_city = (
    delivered.groupby("city")["gmv"]
    .sum()
    .rename("delivered_gmv")
)

refund_city = (
    refunds.groupby("city")["gmv"]
    .sum()
    .rename("refund_gmv")
)

result = pd.concat(
    [delivered_city, refund_city],
    axis=1,
).fillna(0)

result["net_gmv"] = (
    result["delivered_gmv"] + result["refund_gmv"]
)

result = result.sort_values(
    "net_gmv",
    ascending=False,
)

result["rank"] = range(1, len(result) + 1)

print("\n========== QUESTION 2: NET GMV BY CITY ==========")
print(result.round(2).to_string())

print("\n========== RECONCILIATION ==========")
print("Delivered GMV:", round(delivered["gmv"].sum(), 2))
print("Refund GMV:", round(refunds["gmv"].sum(), 2))
print("Net GMV:", round(result["net_gmv"].sum(), 2))
print("Refund rows attributed:", len(refunds))

output = DATA / "city_net_gmv_analysis.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. Nothing was overwritten."
    )

result.to_csv(output)

print("\nSaved:", output)
print("CITY GMV ANALYSIS COMPLETED.")
