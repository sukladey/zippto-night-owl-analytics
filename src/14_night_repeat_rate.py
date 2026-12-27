
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")
orders = pd.read_csv(DATA / "orders_clean.csv")

LAUNCH_DATE = "2026-09-28"

orders["order_date"] = pd.to_datetime(orders["order_date"])

night_orders = orders[
    (orders["order_date"] >= LAUNCH_DATE)
    & (orders["day_type"] == "Night")
].copy()

customer_frequency = (
    night_orders.groupby("customer_id")
    .agg(
        night_orders=("order_id", "nunique")
    )
)

total_night_customers = len(customer_frequency)

repeat_customers = (
    customer_frequency["night_orders"] >= 2
).sum()

repeat_rate = (
    repeat_customers / total_night_customers * 100
)

print("\n========== QUESTION 8: NIGHT REPEAT RATE ==========")
print("Customers with at least 1 night order:", total_night_customers)
print("Customers with 2+ night orders:", repeat_customers)
print("Customers with exactly 1 night order:",
      total_night_customers - repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")

print("\n========== FREQUENCY DISTRIBUTION ==========")
print(
    customer_frequency["night_orders"]
    .value_counts()
    .sort_index()
    .head(10)
    .to_string()
)

output = DATA / "night_repeat_rate.csv"

if output.exists():
    raise FileExistsError(
        f"{output} already exists. Nothing was overwritten."
    )

customer_frequency.to_csv(output)

print("\nSaved:", output)
print("NIGHT REPEAT ANALYSIS COMPLETED.")
