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
        on_time_orders=("is_on_time", "sum"),
        on_time_rate_pct=("is_on_time", "mean"),
    )
)

result = result.reindex(["Night", "Day"])
result["on_time_rate_pct"] *= 100

print("\n========== QUESTION 5: ON-TIME DELIVERY ==========")
print(result.round(2).to_string())

night_rate = result.loc["Night", "on_time_rate_pct"]
day_rate = result.loc["Day", "on_time_rate_pct"]

print("\n========== ON-TIME COMPARISON ==========")
print("Night on-time rate:", round(night_rate, 2), "%")
print("Day on-time rate:", round(day_rate, 2), "%")
print("Difference (percentage points):", round(night_rate - day_rate, 2))

output = DATA / "on_time_analysis.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. Nothing was overwritten."
    )

result.to_csv(output)

print("\nSaved:", output)
print("ON-TIME ANALYSIS COMPLETED.")