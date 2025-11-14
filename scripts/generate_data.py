#!/usr/bin/env python3
"""
Generate synthetic ecommerce CSV files inside the ./data directory.

Outputs:
1. customers.csv (customer_id, name, email, phone, city)
2. products.csv (product_id, name, category, price)
3. orders.csv (order_id, customer_id, order_date, total_amount)
4. order_items.csv (item_id, order_id, product_id, quantity, price)
5. payments.csv (payment_id, order_id, payment_method, status, amount)

Each file gets 20–40 rows by default, and the data is internally consistent.
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple


CUSTOMER_CITIES = [
    "New York",
    "Los Angeles",
    "Chicago",
    "Houston",
    "Seattle",
    "Boston",
    "San Francisco",
    "Austin",
    "Denver",
    "Miami",
]

CUSTOMER_NAMES = [
    "Alex Johnson",
    "Taylor Smith",
    "Jordan Lee",
    "Morgan Brown",
    "Casey Davis",
    "Riley Wilson",
    "Jamie Clark",
    "Avery Lewis",
    "Devon Walker",
    "Quinn Young",
    "Hayden Allen",
    "Cameron Hill",
    "Parker Scott",
    "Reese Adams",
    "Rowan Baker",
    "Dakota Perez",
    "Emerson Rivera",
    "Finley Cooper",
    "Harper Reed",
    "Lane Turner",
]

CATEGORIES = [
    "Electronics",
    "Home Goods",
    "Beauty",
    "Fitness",
    "Outdoors",
    "Toys",
    "Pet Supplies",
]

PRODUCT_NAMES = [
    "Wireless Earbuds",
    "Smart Speaker",
    "Yoga Mat",
    "Insulated Bottle",
    "LED Desk Lamp",
    "Camping Stove",
    "Travel Backpack",
    "Portable Charger",
    "Noise Cancelling Headphones",
    "Action Camera",
    "Running Shoes",
    "Gaming Mouse",
    "Coffee Grinder",
    "Air Purifier",
    "Weighted Blanket",
]

PAYMENT_METHODS = ["credit_card", "paypal", "apple_pay", "google_pay"]
PAYMENT_STATUSES = ["pending", "completed", "failed", "refunded"]


def cls_random_date(days_back: int = 120) -> datetime:
    return datetime.utcnow() - timedelta(
        days=random.randint(0, days_back),
        seconds=random.randint(0, 24 * 3600),
    )


def ensure_data_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def generate_customers(count: int) -> List[Dict[str, str]]:
    customers = []
    for idx in range(1, count + 1):
        name = random.choice(CUSTOMER_NAMES)
        email = f"{name.lower().replace(' ', '.')}{idx}@example.com"
        phone = f"+1-555-{random.randint(200, 999):03}-{random.randint(1000, 9999):04}"
        city = random.choice(CUSTOMER_CITIES)
        customers.append(
            {
                "customer_id": str(idx),
                "name": name,
                "email": email,
                "phone": phone,
                "city": city,
            }
        )
    return customers


def generate_products(count: int) -> List[Dict[str, str]]:
    products = []
    for idx in range(1, count + 1):
        name = random.choice(PRODUCT_NAMES)
        category = random.choice(CATEGORIES)
        price = f"{random.uniform(10, 300):.2f}"
        products.append(
            {
                "product_id": str(idx),
                "name": name,
                "category": category,
                "price": price,
            }
        )
    return products


def generate_orders(
    count: int,
    customers: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    orders = []
    for idx in range(1, count + 1):
        customer = random.choice(customers)
        order_date = cls_random_date().strftime("%Y-%m-%d")
        total_amount = f"{random.uniform(50, 500):.2f}"
        orders.append(
            {
                "order_id": str(idx),
                "customer_id": customer["customer_id"],
                "order_date": order_date,
                "total_amount": total_amount,
            }
        )
    return orders


def generate_order_items(
    orders: List[Dict[str, str]],
    products: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    order_items: List[Dict[str, str]] = []
    item_id = 1
    for order in orders:
        num_items = random.randint(1, 4)
        for _ in range(num_items):
            product = random.choice(products)
            quantity = random.randint(1, 5)
            price = product["price"]
            order_items.append(
                {
                    "item_id": str(item_id),
                    "order_id": order["order_id"],
                    "product_id": product["product_id"],
                    "quantity": str(quantity),
                    "price": price,
                }
            )
            item_id += 1
    return order_items


def generate_payments(
    orders: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    payments: List[Dict[str, str]] = []
    for idx, order in enumerate(orders, start=1):
        payments.append(
            {
                "payment_id": str(idx),
                "order_id": order["order_id"],
                "payment_method": random.choice(PAYMENT_METHODS),
                "status": random.choice(PAYMENT_STATUSES),
                "amount": order["total_amount"],
            }
        )
    return payments


def write_csv(path: Path, rows: List[Dict[str, str]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic ecommerce CSVs.")
    parser.add_argument("--min-rows", type=int, default=20, help="Minimum rows per table.")
    parser.add_argument("--max-rows", type=int, default=40, help="Maximum rows per table.")
    parser.add_argument("--output-dir", type=Path, default=Path("data"), help="Directory to store CSV files.")
    parser.add_argument("--seed", type=int, help="Optional random seed for reproducibility.")
    args = parser.parse_args()

    if args.min_rows < 1 or args.max_rows < args.min_rows:
        raise ValueError("Invalid row bounds provided.")

    if args.seed is not None:
        random.seed(args.seed)

    ensure_data_dir(args.output_dir)

    num_customers = random.randint(args.min_rows, args.max_rows)
    num_products = random.randint(args.min_rows, args.max_rows)
    num_orders = random.randint(args.min_rows, args.max_rows)

    customers = generate_customers(num_customers)
    products = generate_products(num_products)
    orders = generate_orders(num_orders, customers)
    order_items = generate_order_items(orders, products)
    payments = generate_payments(orders)

    files: List[Tuple[str, List[Dict[str, str]]]] = [
        ("customers.csv", customers),
        ("products.csv", products),
        ("orders.csv", orders),
        ("order_items.csv", order_items),
        ("payments.csv", payments),
    ]

    for filename, rows in files:
        path = args.output_dir / filename
        write_csv(path, rows)
        print(f"Wrote {len(rows):4d} rows to {path}")


if __name__ == "__main__":
    main()

