# Ecommerce Project

This repository illustrates a lightweight ecommerce analytics stack. The focus is on defining a relational schema (`schema.sql`) plus a trio of helper scripts in `scripts/` you can adapt for data generation, ingestion, and ad-hoc querying.

## Project Layout
- `schema.sql` – canonical database schema for customers, products, orders, and related tables.
- `data/` – place CSV or Parquet seed files here (empty by default).
- `scripts/generate_data.py` – stub for synthetic data creation.
- `scripts/ingest_data.py` – stub for loading data into the target database.
- `scripts/run_query.py` – stub for executing analysis queries.

## Getting Started
1. **Create the database schema**
   ```bash
   sqlite3 ecommerce.db < schema.sql
   ```
   Adapt the command for Postgres or another RDBMS as needed.
2. **Add seed data**
   - Generate synthetic data by implementing `scripts/generate_data.py`, or drop CSVs into `data/`.
   - Update `scripts/ingest_data.py` to load those files into your database.
3. **Query the data**
   - Extend `scripts/run_query.py` with analytics or dashboards that read from the same database.

## Table Summary

| Table | Purpose |
| --- | --- |
| `customers` | Basic profile info for each shopper. |
| `categories` | Product categorization metadata. |
| `products` | Catalog entries tied to categories and inventory. |
| `orders` | Top-level orders placed by customers. |
| `order_items` | Line items within each order. |
| `inventory_events` | Auditable stock adjustments. |
| `payments` | Payment attempts and outcomes per order. |

## Next Steps
- Flesh out each script with real logic (data fabrication, ETL, BI queries).
- Add sample datasets under `data/` to validate the schema.
- Layer on tests or notebooks for exploratory analysis.


