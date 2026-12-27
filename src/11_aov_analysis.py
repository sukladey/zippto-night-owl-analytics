
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")
orders = pd.read_csv(DATA / "orders_clean.csv")

LAUNCH_DATE = "2026-09-28"

since_launch = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

result = (
    since_launch.groupby("day_type")
    .agg(
        delivered_orders=("order_id", "nunique"),
        total_gmv=("gmv", "sum"),
        average_order_value=("gmv", "mean"),
    )
)

result = result.reindex(["Night", "Day"])

print("\n========== QUESTION 4: AOV BY DAY TYPE ==========")
print(result.round(2).to_string())

night_aov = result.loc["Night", "average_order_value"]
day_aov = result.loc["Day", "average_order_value"]

difference = night_aov - day_aov
difference_pct = (difference / day_aov) * 100

print("\n========== AOV COMPARISON ==========")
print("Night AOV:", round(night_aov, 2))
print("Day AOV:", round(day_aov, 2))
print("Difference (₹):", round(difference, 2))
print("Night AOV difference (%):", round(difference_pct, 2))

output = DATA / "aov_analysis.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. Nothing was overwritten."
    )

result.to_csv(output)

print("\nSaved:", output)
print("AOV ANALYSIS COMPLETED.")
