
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")
orders = pd.read_csv(DATA / "orders_clean.csv")

LAUNCH_DATE = "2026-09-28"

since_launch = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

night_orders = since_launch[
    since_launch["day_type"].eq("Night")
]

day_orders = since_launch[
    since_launch["day_type"].eq("Day")
]

total_orders = len(since_launch)
night_count = len(night_orders)
day_count = len(day_orders)

night_share = (
    night_count / total_orders * 100
    if total_orders else 0
)

print("\n========== QUESTION 3: NIGHT ORDER SHARE ==========")
print("Launch-period delivered orders:", total_orders)
print("Night orders:", night_count)
print("Day orders:", day_count)
print("Night order share (%):", round(night_share, 2))

print("\n========== RECONCILIATION ==========")
print("Night + day:", night_count + day_count)
print("Matches total:", night_count + day_count == total_orders)

output = DATA / "night_order_share.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. Nothing was overwritten."
    )

pd.DataFrame([{
    "total_orders": total_orders,
    "night_orders": night_count,
    "day_orders": day_count,
    "night_share_pct": night_share,
}]).to_csv(output, index=False)

print("\nSaved:", output)
print("NIGHT ORDER SHARE ANALYSIS COMPLETED.")
