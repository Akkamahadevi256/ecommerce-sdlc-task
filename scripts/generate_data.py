#!/usr/bin/env python3
"""
Generate synthetic ecommerce data that matches the schema in `schema.sql`.
Writes CSV files into the `data/` directory by default.
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple


FIRST_NAMES = [
    "Alex",
    "Jordan",
    "Casey",
    "Taylor",
    "Morgan",
    "Riley",
    "Jamie",
    "Quinn",
    "Cameron",
    "Devon",
]

LAST_NAMES = [
    "Smith",
    "Johnson",
    "Brown",
    "Davis",
    "Miller",
    "Wilson",
    "Moore",
    "Taylor",
    "Anderson",
    "Thomas",
]

CATEGORY_TEMPLATES = [
    ("Electronics", "Consumer electronics and gadgets"),
    ("Home", "Furniture and household items"),
    ("Beauty", "Cosmetics and personal care"),
    ("Sports", "Sporting goods and apparel"),
    ("Toys", "Kids toys and entertainment"),
]

PRODUCT_ADJECTIVES = [
    "Premium",
    "Eco",
    "Compact",
    "Wireless",
    "Smart",
    "Classic",
    "Modern",
    "Portable",
    "Deluxe",
    "Essential",
]

PRODUCT_NOUNS = [
    "Speaker",
    "Lamp",
    "Backpack",
    "Bottle",
    "Watch",
    "Gloves",
    "Camera",
    "Shoes",
    "Headphones",
    "Tumbler",
]

ORDER_STATUSES = ["pending", "processing", "shipped", "delivered", "cancelled"]
PAYMENT_METHODS = ["credit_card", "paypal", "gift_card"]
PAYMENT_STATUSES = ["pending", "captured", "failed", "refunded"]


def random_timestamp(days_back: int = 90) -> datetime:
    delta_days = random.randint(0, days_back)
    delta_seconds = random.randint(0, 24 * 3600)
    return datetime.utcnow() - timedelta(days=delta_days, seconds=delta_seconds)


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def generate_customers(count: int) -> List[Dict[str, object]]:
    customers = []
    for customer_id in range(1, count + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email = f"{first.lower()}.{last.lower()}{customer_id}@example.com"
        phone = f"+1-555-{random.randint(100, 999):03}-{random.randint(1000, 9999):04}"
        created_at = random_timestamp().isoformat(timespec="seconds")
        customers.append(
            {
                "customer_id": customer_id,
                "first_name": first,
                "last_name": last,
                "email": email,
                "phone": phone,
                "created_at": created_at,
            }
        )
    return customers


def generate_categories() -> List[Dict[str, object]]:
    categories = []
    for idx, (name, description) in enumerate(CATEGORY_TEMPLATES, start=1):
        categories.append(
            {
                "category_id": idx,
                "name": name,
                "description": description,
            }
        )
    return categories


def generate_products(count: int, categories: List[Dict[str, object]]) -> List[Dict[str, object]]:
    products = []
    for product_id in range(1, count + 1):
        adjective = random.choice(PRODUCT_ADJECTIVES)
        noun = random.choice(PRODUCT_NOUNS)
        name = f"{adjective} {noun}"
        description = f"{name} from our seasonal collection."
        price = round(random.uniform(5, 250), 2)
        sku = f"SKU-{product_id:05}"
        stock_quantity = random.randint(0, 250)
        category = random.choice(categories)["category_id"]
        created_at = random_timestamp().isoformat(timespec="seconds")
        products.append(
            {
                "product_id": product_id,
                "category_id": category,
                "name": name,
                "description": description,
                "price": price,
                "sku": sku,
                "stock_quantity": stock_quantity,
                "is_active": 1 if random.random() > 0.05 else 0,
                "created_at": created_at,
            }
        )
    return products


def generate_orders(
    count: int,
    customers: List[Dict[str, object]],
    products: List[Dict[str, object]],
) -> Tuple[List[Dict[str, object]], List[Dict[str, object]], List[Dict[str, object]]]:
    orders: List[Dict[str, object]] = []
    order_items: List[Dict[str, object]] = []
    payments: List[Dict[str, object]] = []
    order_item_id = 1
    payment_id = 1

    for order_id in range(1, count + 1):
        customer = random.choice(customers)
        placed_at = random_timestamp().isoformat(timespec="seconds")
        status = random.choice(ORDER_STATUSES)
        num_items = random.randint(1, 5)
        line_totals = 0.0
        for _ in range(num_items):
            product = random.choice(products)
            quantity = random.randint(1, 3)
            unit_price = product["price"]
            line_total = round(quantity * unit_price, 2)
            line_totals += line_total
            order_items.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order_id,
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "line_total": line_total,
                }
            )
            order_item_id += 1
        order_total = round(line_totals, 2)
        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer["customer_id"],
                "order_status": status,
                "order_total": order_total,
                "placed_at": placed_at,
                "updated_at": placed_at,
            }
        )

        payment_status = "captured" if status in {"processing", "shipped", "delivered"} else random.choice(
            PAYMENT_STATUSES
        )
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order_id,
                "amount": order_total,
                "payment_method": random.choice(PAYMENT_METHODS),
                "payment_status": payment_status,
                "processed_at": placed_at,
            }
        )
        payment_id += 1

    return orders, order_items, payments


def generate_inventory_events(products: List[Dict[str, object]], events_per_product: int = 2) -> List[Dict[str, object]]:
    events = []
    event_id = 1
    reasons = ["restock", "sale_adjustment", "return", "cycle_count"]
    for product in products:
        for _ in range(events_per_product):
            change_amount = random.randint(-20, 50)
            events.append(
                {
                    "event_id": event_id,
                    "product_id": product["product_id"],
                    "change_amount": change_amount,
                    "reason": random.choice(reasons),
                    "recorded_at": random_timestamp().isoformat(timespec="seconds"),
                }
            )
            event_id += 1
    return events


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic ecommerce CSV data.")
    parser.add_argument("--customers", type=int, default=50, help="Number of customers to generate")
    parser.add_argument("--products", type=int, default=40, help="Number of products to generate")
    parser.add_argument("--orders", type=int, default=75, help="Number of orders to generate")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--output-dir", type=Path, default=Path("data"), help="Directory for CSV output")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    ensure_output_dir(args.output_dir)

    customers = generate_customers(args.customers)
    categories = generate_categories()
    products = generate_products(args.products, categories)
    orders, order_items, payments = generate_orders(args.orders, customers, products)
    inventory_events = generate_inventory_events(products)

    file_specs = [
        ("customers.csv", list(customers[0].keys()), customers),
        ("categories.csv", list(categories[0].keys()), categories),
        ("products.csv", list(products[0].keys()), products),
        ("orders.csv", list(orders[0].keys()), orders),
        ("order_items.csv", list(order_items[0].keys()), order_items),
        ("inventory_events.csv", list(inventory_events[0].keys()), inventory_events),
        ("payments.csv", list(payments[0].keys()), payments),
    ]

    for filename, header, rows in file_specs:
        out_path = args.output_dir / filename
        write_csv(out_path, header, rows)
        print(f"Wrote {len(rows):4d} rows to {out_path}")


if __name__ == "__main__":
    main()


