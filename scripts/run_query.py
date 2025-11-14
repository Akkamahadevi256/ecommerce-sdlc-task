#!/usr/bin/env python3
"""
Run canned analytics queries against the ecommerce SQLite database.

Examples
--------
List top products by revenue:
    python scripts/run_query.py top-products --limit 5

Run arbitrary SQL:
    python scripts/run_query.py sql "SELECT COUNT(*) FROM customers"
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path
from typing import List, Sequence, Tuple


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_all(conn: sqlite3.Connection, query: str, params: Sequence = ()) -> List[sqlite3.Row]:
    cur = conn.execute(query, params)
    rows = cur.fetchall()
    cur.close()
    return rows


def render_table(rows: List[sqlite3.Row]) -> str:
    if not rows:
        return "(no rows)"
    headers = rows[0].keys()
    col_widths = [max(len(str(row[col])) for row in rows) for col in headers]
    col_widths = [max(width, len(header)) for width, header in zip(col_widths, headers)]

    def format_row(values: Sequence) -> str:
        return " | ".join(str(value).ljust(width) for value, width in zip(values, col_widths))

    line = "-+-".join("-" * width for width in col_widths)
    header_line = format_row(headers)
    data_lines = [format_row([row[col] for col in headers]) for row in rows]
    return "\n".join([header_line, line, *data_lines])


def top_customers(conn: sqlite3.Connection, limit: int) -> str:
    query = """
        SELECT c.customer_id,
               c.first_name || ' ' || c.last_name AS customer_name,
               SUM(o.order_total) AS total_spent,
               COUNT(o.order_id) AS order_count
        FROM customers c
        JOIN orders o ON o.customer_id = c.customer_id
        GROUP BY c.customer_id
        ORDER BY total_spent DESC
        LIMIT ?
    """
    rows = fetch_all(conn, query, (limit,))
    return render_table(rows)


def top_products(conn: sqlite3.Connection, limit: int) -> str:
    query = """
        SELECT p.product_id,
               p.name,
               SUM(oi.quantity) AS units_sold,
               SUM(oi.line_total) AS revenue
        FROM products p
        JOIN order_items oi ON oi.product_id = p.product_id
        GROUP BY p.product_id
        ORDER BY revenue DESC
        LIMIT ?
    """
    rows = fetch_all(conn, query, (limit,))
    return render_table(rows)


def daily_sales(conn: sqlite3.Connection, days: int) -> str:
    query = """
        SELECT DATE(placed_at) AS day,
               COUNT(order_id) AS num_orders,
               SUM(order_total) AS revenue
        FROM orders
        WHERE DATE(placed_at) >= DATE('now', ? || ' days')
        GROUP BY DATE(placed_at)
        ORDER BY day DESC
    """
    rows = fetch_all(conn, query, (-days,))
    return render_table(rows)


def run_sql(conn: sqlite3.Connection, sql: str) -> str:
    rows = fetch_all(conn, sql)
    return render_table(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run analytics queries on the ecommerce SQLite database.")
    parser.add_argument("--db", type=Path, default=Path("ecommerce.db"), help="Path to SQLite DB file.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    top_cust_parser = subparsers.add_parser("top-customers", help="List customers by total spend.")
    top_cust_parser.add_argument("--limit", type=int, default=5, help="Number of customers to return.")

    top_prod_parser = subparsers.add_parser("top-products", help="List products by revenue.")
    top_prod_parser.add_argument("--limit", type=int, default=5, help="Number of products to return.")

    daily_parser = subparsers.add_parser("daily-sales", help="Show recent daily order counts and revenue.")
    daily_parser.add_argument("--days", type=int, default=30, help="Lookback window in days.")

    sql_parser = subparsers.add_parser("sql", help="Execute arbitrary SQL.")
    sql_parser.add_argument("query", help="SQL query string.")

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    conn = connect(args.db)
    try:
        if args.command == "top-customers":
            output = top_customers(conn, args.limit)
        elif args.command == "top-products":
            output = top_products(conn, args.limit)
        elif args.command == "daily-sales":
            output = daily_sales(conn, args.days)
        elif args.command == "sql":
            output = run_sql(conn, args.query)
        else:
            raise ValueError(f"Unknown command {args.command}")
        print(output)
    finally:
        conn.close()


if __name__ == "__main__":
    main()


