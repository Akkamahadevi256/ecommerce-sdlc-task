## Ecommerce Analytics Sandbox

This project simulates a compact ecommerce stack end to end. It can:

1. Fabricate realistic CSV files that resemble raw operational exports.
2. Stand up an SQLite warehouse with a normalized schema.
3. Run multi-table analytics queries—all repeatable with simple CLI commands.

Use it to demo ETL jobs, practice SQL joins, or test BI logic without touching production data.

---

### Key Features
- **Deterministic data generation** – `scripts/generate_data.py` outputs five related CSV files (customers, products, orders, order_items, payments) with consistent IDs and believable values (names, cities, prices, payment methods). Row counts are configurable between 20–40 by default.
- **One-command ingestion** – `scripts/ingest_data.py` creates `db/ecommerce.db`, defines the schema, truncates existing rows, and bulk-loads every CSV with type-aware conversions.
- **Joined reporting** – `scripts/run_query.py` performs a five-table join to display customer, order, product, and payment details in an ASCII table. Perfect for quick sanity checks or demos.
- **Portable + dependency-light** – everything runs on stock Python 3 with SQLite; no external services required.

---

### Repository Layout
```
ecommerce-project/
├── data/                      # Generated CSVs live here
├── db/                        # SQLite database (created on ingest)
├── scripts/
│   ├── generate_data.py       # Synthetic CSV generator
│   ├── ingest_data.py         # SQLite schema + loader
│   └── run_query.py           # Multi-table report
└── README.md
```

---

### Data Model

| Table          | Purpose / Columns                                                                                         |
|----------------|-----------------------------------------------------------------------------------------------------------|
| `customers`    | `customer_id`, `name`, `email`, `phone`, `city` – basic profile information.                              |
| `products`     | `product_id`, `name`, `category`, `price` – catalog entries with categories and price points.             |
| `orders`       | `order_id`, `customer_id`, `order_date`, `total_amount` – top-level order facts linked to customers.      |
| `order_items`  | `item_id`, `order_id`, `product_id`, `quantity`, `price` – individual SKUs per order.                     |
| `payments`     | `payment_id`, `order_id`, `payment_method`, `status`, `amount` – transaction details per order.           |

The generator ensures referential integrity: every `order_items.product_id` exists in `products`, every `orders.customer_id` exists in `customers`, etc.

---

### Workflow
1. **Generate CSV fixtures**
   ```bash
   python scripts/generate_data.py --seed 7 --min-rows 25 --max-rows 35
   ```
2. **Create the SQLite database and ingest data**
   ```bash
   python scripts/ingest_data.py --db db/ecommerce.db --data-dir data
   ```
3. **Run the joined analytics query**
   ```bash
   python scripts/run_query.py --db db/ecommerce.db
   ```

Each command is idempotent, so you can regenerate data or reload the database as often as needed.

---

### CLI Reference

| Script | Key Flags | Description |
|--------|-----------|-------------|
| `generate_data.py` | `--seed`, `--min-rows`, `--max-rows`, `--output-dir` | Control randomness, row counts, and CSV destination. |
| `ingest_data.py` | `--db`, `--data-dir` | Choose where the SQLite file lives and which CSV directory to read. |
| `run_query.py` | `--db` | Point to an existing SQLite file and print the joined report. |

---

### Extending the Project
- **More tables** – add returns, shipments, promotions, etc., by updating both the generator and ingest script.
- **Alternate warehouses** – swap SQLite for Postgres/MySQL by changing the connection code and types.
- **Additional analytics** – build new subcommands in `run_query.py` for top customers, daily revenue, cohort analyses, or export results to CSV.
- **ETL demos** – plug the generator output into your preferred orchestration tool (Airflow, Prefect, Dagster) to showcase pipelines.

---

### Requirements
- Python 3.9+ (standard library only)
- SQLite (bundled with Python)

---

### Next Steps
1. Tweak the data generation ranges to mirror your real workloads.
2. Layer on tests or notebooks to validate business logic.
3. Integrate with visualization tools (Metabase, Superset, etc.) by pointing them at `db/ecommerce.db`.

Enjoy experimenting!