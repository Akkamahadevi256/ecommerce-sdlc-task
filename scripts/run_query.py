#!/usr/bin/env python3
"""
Join-and-report script for /db/ecommerce.db.

It connects to SQLite, runs a multi-table join across:
customers, orders, order_items, products, and payments,
and prints columns:
customer_name, city, order_id, order_date, product_name,
category, quantity, payment_method, status, amount
in a formatted table.
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path
from typing import Sequence


DEFAULT_DB = Path("db") / "ecommerce.db"


QUERY = """
SELECT
    c.name AS customer_name,
    c.city AS city,
    o.order_id,
    o.order_date,
    p.name AS product_name,
    p.category AS category,
    oi.quantity AS quantity,
    pay.payment_method,
    pay.status,
    pay.amount
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN payments pay ON pay.order_id = o.order_id
ORDER BY o.order_date DESC, o.order_id ASC
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run ecommerce join query and print table output.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to SQLite database.")
    return parser.parse_args()


def fetch_rows(db_path: Path) -> Sequence[sqlite3.Row]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(QUERY)
        rows = cur.fetchall()
        cur.close()
        return rows
    finally:
        conn.close()


def format_table(rows: Sequence[sqlite3.Row]) -> str:
    if not rows:
        return "No results found."

    headers = rows[0].keys()
    col_widths = [len(header) for header in headers]
    for row in rows:
        for idx, col in enumerate(headers):
            col_widths[idx] = max(col_widths[idx], len(str(row[col])))

    def format_row(values) -> str:
        return " | ".join(str(value).ljust(col_widths[idx]) for idx, value in enumerate(values))

    separator = "-+-".join("-" * width for width in col_widths)
    header_line = format_row(headers)
    data_lines = [format_row([row[col] for col in headers]) for row in rows]
    return "\n".join([header_line, separator, *data_lines])


def main() -> None:
    args = parse_args()
    rows = fetch_rows(args.db)
    print(format_table(rows))


if __name__ == "__main__":
    main()

