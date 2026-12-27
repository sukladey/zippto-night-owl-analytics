from pathlib import Path
from getpass import getpass
import pandas as pd
import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
BATCH_SIZE = 5000

FILES = {
    "orders_clean": ROOT / "data/processed/orders_clean.csv",
    "refunds_clean": ROOT / "data/processed/refunds_clean.csv",
    "raw_orders": ROOT / "data/raw/extracted/orders.csv",
    "experiment_assignment": ROOT / "data/raw/extracted/experiment_assignment.csv",
    "stores": ROOT / "data/raw/extracted/stores.csv",
    "customers": ROOT / "data/raw/extracted/customers.csv",
    "riders": ROOT / "data/raw/extracted/riders.csv",
}

SCHEMAS = {
    "orders_clean": """
        order_id VARCHAR(40), customer_id VARCHAR(40),
        store_id VARCHAR(40), rider_id VARCHAR(40),
        city VARCHAR(80), created_at VARCHAR(60),
        source_system VARCHAR(60), status VARCHAR(30),
        gmv DECIMAL(14,2), discount DECIMAL(14,2),
        delivery_fee DECIMAL(14,2), promo_code VARCHAR(100),
        promised_minutes INT, delivered_minutes DECIMAL(10,2),
        is_test TINYINT(1), created_at_ist VARCHAR(60),
        order_date DATE, order_hour INT, day_type VARCHAR(20),
        city_original VARCHAR(80), night_enabled TINYINT(1),
        is_on_time TINYINT(1), net_revenue DECIMAL(14,4),
        rider_cost DECIMAL(14,2), packaging_cost DECIMAL(14,2)
    """,
    "refunds_clean": """
        order_id VARCHAR(40), customer_id VARCHAR(40),
        store_id VARCHAR(40), rider_id VARCHAR(40),
        city VARCHAR(80), created_at VARCHAR(60),
        source_system VARCHAR(60), status VARCHAR(30),
        gmv DECIMAL(14,2), discount DECIMAL(14,2),
        delivery_fee DECIMAL(14,2), promo_code VARCHAR(100),
        promised_minutes INT, delivered_minutes DECIMAL(10,2),
        is_test TINYINT(1), created_at_ist VARCHAR(60),
        order_date DATE, order_hour INT, day_type VARCHAR(20),
        city_original VARCHAR(80), night_enabled TINYINT(1),
        base_order_id VARCHAR(40), refund_link_valid TINYINT(1),
        refund_net_revenue DECIMAL(14,4)
    """,
    "raw_orders": """
        order_id VARCHAR(40), customer_id VARCHAR(40),
        store_id VARCHAR(40), rider_id VARCHAR(40),
        city VARCHAR(80), created_at VARCHAR(60),
        source_system VARCHAR(60), status VARCHAR(30),
        gmv DECIMAL(14,2), discount DECIMAL(14,2),
        delivery_fee DECIMAL(14,2), promo_code VARCHAR(100),
        promised_minutes INT, delivered_minutes DECIMAL(10,2),
        is_test TINYINT(1)
    """,
    "experiment_assignment": """
        customer_id VARCHAR(40), experiment_group VARCHAR(40),
        assigned_at DATE
    """,
    "stores": """
        store_id VARCHAR(40), city VARCHAR(80),
        night_enabled TINYINT(1)
    """,
    "customers": """
        customer_id VARCHAR(40), city VARCHAR(80),
        signup_date DATE
    """,
    "riders": """
        rider_id VARCHAR(40), city VARCHAR(80)
    """,
}

BOOLEAN_COLUMNS = {
    "is_test", "night_enabled", "is_on_time", "refund_link_valid"
}

def clean_value(column, value):
    if value is None or pd.isna(value) or value == "":
        return None

    if column in BOOLEAN_COLUMNS:
        value = str(value).strip().lower()
        if value in ("true", "1", "yes"):
            return 1
        if value in ("false", "0", "no"):
            return 0
        raise ValueError(f"Invalid boolean in {column}: {value}")

    return value

def main():
    print("ZIPTTO NIGHT OWL - MYSQL DATA IMPORT")
    print("=" * 48)

    for name, path in FILES.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing source file: {path}")

    password = getpass("MySQL root password: ")

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database="zippto_night_owl",
    )

    cursor = connection.cursor()

    try:
        for table, columns_sql in SCHEMAS.items():
            cursor.execute(
                f"CREATE TABLE IF NOT EXISTS `{table}` ({columns_sql}) "
                "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
            )

        connection.commit()

        for table in SCHEMAS:
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            count = cursor.fetchone()[0]
            if count:
                raise RuntimeError(
                    f"Table {table} already contains {count} rows. "
                    "Import stopped to prevent duplicate data."
                )

        total_imported = {}

        for table, path in FILES.items():
            print(f"\nImporting {table}...")
            imported = 0

            for frame in pd.read_csv(
                path,
                dtype=str,
                keep_default_na=False,
                chunksize=BATCH_SIZE,
                encoding="utf-8-sig",
            ):
                columns = list(frame.columns)

                if table == "orders_clean":
                    expected = list(SCHEMAS.keys())
                    # Header validation is handled below against source columns.
                expected_columns = {
                    "orders_clean": [
                        "order_id", "customer_id", "store_id", "rider_id",
                        "city", "created_at", "source_system", "status",
                        "gmv", "discount", "delivery_fee", "promo_code",
                        "promised_minutes", "delivered_minutes", "is_test",
                        "created_at_ist", "order_date", "order_hour",
                        "day_type", "city_original", "night_enabled",
                        "is_on_time", "net_revenue", "rider_cost",
                        "packaging_cost"
                    ],
                    "refunds_clean": [
                        "order_id", "customer_id", "store_id", "rider_id",
                        "city", "created_at", "source_system", "status",
                        "gmv", "discount", "delivery_fee", "promo_code",
                        "promised_minutes", "delivered_minutes", "is_test",
                        "created_at_ist", "order_date", "order_hour",
                        "day_type", "city_original", "night_enabled",
                        "base_order_id", "refund_link_valid",
                        "refund_net_revenue"
                    ],
                    "raw_orders": [
                        "order_id", "customer_id", "store_id", "rider_id",
                        "city", "created_at", "source_system", "status",
                        "gmv", "discount", "delivery_fee", "promo_code",
                        "promised_minutes", "delivered_minutes", "is_test"
                    ],
                    "experiment_assignment": [
                        "customer_id", "experiment_group", "assigned_at"
                    ],
                    "stores": ["store_id", "city", "night_enabled"],
                    "customers": ["customer_id", "city", "signup_date"],
                    "riders": ["rider_id", "city"],
                }[table]

                if columns != expected_columns:
                    raise ValueError(
                        f"CSV header mismatch for {table}: {columns}"
                    )

                placeholders = ", ".join(["%s"] * len(columns))
                column_sql = ", ".join(f"`{c}`" for c in columns)
                insert_sql = (
                    f"INSERT INTO `{table}` ({column_sql}) "
                    f"VALUES ({placeholders})"
                )

                rows = [
                    tuple(clean_value(col, value)
                          for col, value in row.items())
                    for row in frame.to_dict(orient="records")
                ]

                cursor.executemany(insert_sql, rows)
                connection.commit()
                imported += len(rows)

                print(f"  Imported {imported:,} rows", end="\r")

            total_imported[table] = imported
            print(f"  Complete: {imported:,} rows")

        print("\n" + "=" * 48)
        print("IMPORT SUMMARY")
        print("=" * 48)

        for table, expected_count in total_imported.items():
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            actual_count = cursor.fetchone()[0]
            print(f"{table}: {actual_count:,} rows")

            if actual_count != expected_count:
                raise RuntimeError(
                    f"Row count mismatch for {table}: "
                    f"expected {expected_count}, got {actual_count}"
                )

        print("\nSUCCESS: All seven tables imported and verified.")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    main()
