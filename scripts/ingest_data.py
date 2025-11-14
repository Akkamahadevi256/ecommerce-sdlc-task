#!/usr/bin/env python3
"""
Load CSV files from the `data/` directory into the ecommerce database schema.

Typical usage:
    python scripts/ingest_data.py --schema schema.sql --db ecommerce.db
"""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path
from typing import Iterable, List, Tuple


TABLE_SPECS: List[Tuple[str, List[str]]] = [
    ("customers", ["customer_id", "first_name", "last_name", "email", "phone", "created_at"]),
    ("categories", ["category_id", "name", "description"]),
    (
        "products",
        ["product_id", "category_id", "name", "description", "price", "sku", "stock_quantity", "is_active", "created_at"],
    ),
    ("orders", ["order_id", "customer_id", "order_status", "order_total", "placed_at", "updated_at"]),
    (
        "order_items",
        ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "line_total"],
    ),
    (
        "inventory_events",
        ["event_id", "product_id", "change_amount", "reason", "recorded_at"],
    ),
    (
        "payments",
        ["payment_id", "order_id", "amount", "payment_method", "payment_status", "processed_at"],
    ),
]


def apply_schema(conn: sqlite3.Connection, schema_path: Path) -> None:
    sql = schema_path.read_text(encoding="utf-8")
    conn.executescript(sql)
    conn.commit()


def truncate_tables(conn: sqlite3.Connection, tables: Iterable[str]) -> None:
    for table in tables:
        conn.execute(f"DELETE FROM {table}")
    conn.commit()


def load_table(conn: sqlite3.Connection, table: str, columns: List[str], csv_path: Path) -> int:
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV file for table '{table}': {csv_path}")

    placeholders = ", ".join("?" for _ in columns)
    insert_sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = [
            tuple(row[column] for column in columns)
            for row in reader
        ]

    conn.executemany(insert_sql, rows)
    conn.commit()
    return len(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest ecommerce CSV data into SQLite.")
    parser.add_argument("--db", type=Path, default=Path("ecommerce.db"), help="SQLite database file path.")
    parser.add_argument("--data-dir", type=Path, default=Path("data"), help="Directory containing CSV exports.")
    parser.add_argument("--schema", type=Path, help="Optional schema SQL file to (re)apply before loading data.")
    parser.add_argument("--truncate", action="store_true", help="Delete existing rows before inserting new data.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    conn = sqlite3.connect(args.db)

    try:
        if args.schema:
            print(f"Applying schema from {args.schema} ...")
            apply_schema(conn, args.schema)

        if args.truncate and not args.schema:
            print("Truncating existing data ...")
            truncate_tables(conn, [name for name, _ in TABLE_SPECS])

        for table, columns in TABLE_SPECS:
            csv_path = args.data_dir / f"{table}.csv"
            count = load_table(conn, table, columns, csv_path)
            print(f"Loaded {count:4d} rows into {table}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()


