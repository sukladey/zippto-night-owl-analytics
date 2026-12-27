
import pandas as pd
from pathlib import Path

RAW = Path("data/raw/extracted")
orders = pd.read_csv(RAW / "orders.csv")

print("\n========== CITY VARIATIONS ==========")
print(
    orders["city"]
    .value_counts(dropna=False)
    .sort_values(ascending=False)
    .to_string()
)

print("\n========== CITY VARIATIONS BY SOURCE ==========")
print(
    pd.crosstab(
        orders["city"],
        orders["source_system"],
        dropna=False,
    ).to_string()
)

print("\n========== SOURCE SYSTEMS ==========")
print(
    orders["source_system"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n========== STATUS BY SOURCE ==========")
print(
    pd.crosstab(
        orders["source_system"],
        orders["status"],
        dropna=False,
    ).to_string()
)

print("\n========== MISSING VALUES ==========")
print(
    orders.isna()
    .sum()
    .sort_values(ascending=False)
    .to_string()
)

print("\n========== PROFILE COMPLETE ==========")
