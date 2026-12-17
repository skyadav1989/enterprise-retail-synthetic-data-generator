# GlobalRetail — Enterprise Retail Synthetic Data Generator

A reusable synthetic enterprise data sandbox for FDE, AI engineering, data engineering,
RAG, agentic AI and enterprise integration portfolios.

**All generated records are fictional and synthetic.** The APIs imitate common business
operations; they are not official SAP, Salesforce or Adobe Commerce products.

## Quick start

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate.py --profile demo
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Generate enterprise-scale data

```bash
python generate.py --profile enterprise --output data/enterprise
```

This profile creates 60,000 products, 50,000 customers, 200,000 orders,
up to 1,000,000 order lines, 50 warehouses, 3,000,000 inventory rows,
100,000 CRM cases and 30,000 purchase orders. It may require significant
disk space and generation time. Start with the demo profile.

Custom example:
```bash
python generate.py --products 10000 --customers 5000 --orders 20000 \
  --warehouses 12 --suppliers 300 --cases 10000 --purchase-orders 5000
```

Optional Parquet:
```bash
python generate.py --profile demo --parquet
```

## Example API calls

```bash
curl http://127.0.0.1:8000/pim/products/MAT-000001
curl http://127.0.0.1:8000/magento/products/MAT-000001
curl http://127.0.0.1:8000/sap/inventory/MAT-000001
curl http://127.0.0.1:8000/magento/orders/ORD-00000001
curl "http://127.0.0.1:8000/salesforce/cases?limit=10"
curl http://127.0.0.1:8000/wms/warehouses
```

Optional demo tenant header: `X-Tenant-ID: TENANT-001`.
This is only a demonstration boundary, not production authentication. Production systems
must validate signed OAuth2/JWT claims and enforce authorization on every query.

## Generated files

- `products.csv` — PIM product master
- `customers.csv` — customer master
- `warehouses.csv` — plant and warehouse master
- `suppliers.csv` — supplier master
- `inventory.csv` — SAP-style stock by plant and storage location
- `orders.csv` — Magento-style order headers
- `order_items.csv` — order lines
- `purchase_orders.csv` — ERP purchasing
- `crm_cases.csv` — Salesforce-style support cases
- `events.jsonl` — synthetic business events
- `product_documents.jsonl` and `documents/*.md` — RAG documents
- `manifest.json` — generation metadata and row counts

## Shared identifiers

- `inventory.sku` -> `products.sku`
- `orders.customer_id` -> `customers.customer_id`
- `order_items.order_id` -> `orders.order_id`
- `order_items.sku` -> `products.sku`
- `crm_cases.customer_id` -> `customers.customer_id`
- `purchase_orders.supplier_id` -> `suppliers.supplier_id`
- `purchase_orders.warehouse_id` -> `warehouses.warehouse_id`

## Suggested extensions

1. Load raw files into S3 and Databricks Bronze.
2. Transform with PySpark and Delta Lake into Silver/Gold.
3. Register governed tables in Unity Catalog.
4. Ingest product documents into a RAG index.
5. Produce/consume events with Kafka.
6. Add MCP tools for product, inventory, order and case lookup.
7. Add JWT/OAuth2, tenant isolation, audit logs and data-quality checks.

Check external dataset licenses before redistributing third-party data. This project itself
generates synthetic data and does not connect to real enterprise systems.
