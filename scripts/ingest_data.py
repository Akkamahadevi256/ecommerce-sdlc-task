#!/usr/bin/env python3
"""
Create an SQLite database and ingest ecommerce CSV files from ./data.

Steps:
1. Drop existing tables (avoids FK conflicts).
2. Recreate tables: customers, products, orders, order_items, payments.
3. Load CSV files into these tables.
4. Print 'Data ingestion complete' when finished.
"""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Sequence

DB_DEFAULT = Path("db") / "ecommerce.db"
DATA_DEFAULT = Path("data")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    city TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TEXT NOT NULL,
    total_amount REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    payment_method TEXT NOT NULL,
    status TEXT NOT NULL,
    amount REAL NOT NULL
);
"""

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest ecommerce CSVs into SQLite.")
    parser.add_argument("--db", type=Path, default=DB_DEFAULT, help="Path to SQLite database")
    parser.add_argument("--data-dir", type=Path, default=DATA_DEFAULT, help="Directory of CSV files")
    return parser.parse_args()

# -----------------------
# FIX 1: Drop tables cleanly
# -----------------------
def drop_tables(conn: sqlite3.Connection, tables: Iterable[str]) -> None:
    conn.execute("PRAGMA foreign_keys = OFF;")
    for table in tables:
        conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()
    conn.execute("PRAGMA foreign_keys = ON;")

def ensure_db(conn: sqlite3.Connection) -> None:
    conn.executescript(CREATE_TABLE_SQL)
    conn.commit()

def identity(value: str) -> str:
    return value

def to_int(value: str) -> int:
    return int(value)

def to_float(value: str) -> float:
    return float(value)

TABLE_SPECS: Dict[str, Dict[str, object]] = {
    "customers": {
        "columns": ["customer_id", "name", "email", "phone", "city"],
        "converters": [to_int, identity, identity, identity, identity],
    },
    "products": {
        "columns": ["product_id", "name", "category", "price"],
        "converters": [to_int, identity, identity, to_float],
    },
    "orders": {
        "columns": ["order_id", "customer_id", "order_date", "total_amount"],
        "converters": [to_int, to_int, identity, to_float],
    },
    "order_items": {
        "columns": ["item_id", "order_id", "product_id", "quantity", "price"],
        "converters": [to_int, to_int, to_int, to_int, to_float],
    },
    "payments": {
        "columns": ["payment_id", "order_id", "payment_method", "status", "amount"],
        "converters": [to_int, to_int, identity, identity, to_float],
    },
}

def convert_row(row: Dict[str, str], converters: Sequence[Callable[[str], object]], columns: Sequence[str]) -> List[object]:
    return [conv(row[col]) for conv, col in zip(converters, columns)]

def load_table(
    conn: sqlite3.Connection,
    table: str,
    data_dir: Path,
    columns: Sequence[str],
    converters: Sequence[Callable[[str], object]],
) -> int:

    csv_path = data_dir / f"{table}.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV: {csv_path}")

    with csv_path.open("r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        rows = [convert_row(row, converters, columns) for row in reader]

    placeholders = ", ".join("?" for _ in columns)
    insert_sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"

    conn.executemany(insert_sql, rows)
    conn.commit()

    return len(rows)

def main() -> None:
    args = parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(args.db)

    try:
        # Fix: Drop → Recreate → Load
        drop_tables(conn, TABLE_SPECS.keys())  # FIXED
        ensure_db(conn)

        for table, spec in TABLE_SPECS.items():
            count = load_table(
                conn,
                table,
                args.data_dir,
                spec["columns"],     # type: ignore
                spec["converters"],  # type: ignore
            )
            print(f"Loaded {count:4d} rows into {table}")

        print("Data ingestion complete")

    finally:
        conn.close()

if __name__ == "__main__":
    main()
