
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

ORDERS_FILE = DATA / "orders_clean.csv"
REFUNDS_FILE = DATA / "refunds_clean.csv"


def load_orders():
    return pd.read_csv(ORDERS_FILE)


def load_refunds():
    return pd.read_csv(REFUNDS_FILE)


def test_cleaned_data_files_exist():
    assert ORDERS_FILE.exists()
    assert REFUNDS_FILE.exists()


def test_delivered_orders_have_unique_ids():
    orders = load_orders()
    assert orders["order_id"].is_unique


def test_refund_records_have_unique_ids():
    refunds = load_refunds()
    assert refunds["order_id"].is_unique


def test_cleaned_orders_contain_only_delivered_status():
    orders = load_orders()
    assert set(orders["status"].dropna().unique()) == {"DELIVERED"}


def test_no_test_orders_remain():
    orders = load_orders()
    assert not orders["is_test"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    ).any()


def test_city_values_are_canonical():
    orders = load_orders()
    expected_cities = {
        "Bengaluru",
        "Mumbai",
        "Gurugram",
        "Hyderabad",
    }
    assert set(orders["city"].dropna().unique()) == expected_cities


def test_night_and_day_classification():
    orders = load_orders()

    night_hours = orders.loc[
        orders["day_type"] == "Night", "order_hour"
    ]
    day_hours = orders.loc[
        orders["day_type"] == "Day", "order_hour"
    ]

    assert night_hours.between(0, 3).all()
    assert day_hours.between(4, 23).all()


def test_delivered_orders_have_delivery_duration():
    orders = load_orders()
    assert orders["delivered_minutes"].notna().all()


def test_refund_gmv_is_negative():
    refunds = load_refunds()
    assert (refunds["gmv"] < 0).all()


def test_refunds_have_valid_order_links():
    refunds = load_refunds()
    assert refunds["refund_link_valid"].astype(str).str.lower().isin(
        ["true", "1"]
    ).all()


def test_expected_cleaned_order_count():
    orders = load_orders()
    assert len(orders) == 316981


def test_expected_refund_count():
    refunds = load_refunds()
    assert len(refunds) == 10005
