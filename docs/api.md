# API reference

OpenAPI: http://localhost:8000/docs (generated at runtime); JSON at /openapi.json.
All /v1 endpoints require X-API-Key matching INTERNAL_API_TOKEN (minimum 24 characters).

| Method/path | Request | Response |
|---|---|---|
| GET /health | none | status ok if DB connection works |
| GET /v1/metrics | none | inventory forecasts, supplier scores, POs, alerts and report |
| POST /v1/scans | none | KPI object; inserts exception outbox events |
| POST /v1/suppliers | id, name, lead_days | 200 master data upsert |
| POST /v1/inventory | sku, name, supplier_id, on_hand | 200 authoritative stock snapshot upsert |
| POST /v1/orders | id, sku, qty positive integer, due ISO date | 201 order; repeat returns same |
| POST /v1/receipts | id, received ISO date | 200 received order; rejects future dates |
| POST /v1/sales | sku, day ISO past date, qty nonnegative | 200 upserted observation |
| POST /v1/reports | none | mode and content, persisted by date |
| POST /v1/notifications | none | outbox status or sent count |
| GET / | none | local control tower HTML |

400-series: 401 invalid token, 404 unknown SKU/order, 409 conflicting idempotency key, 422 invalid payload/date, 503 incomplete SMTP settings. 500 means inspect service logs and database. Workflow webhook routes /webhook/supply-orders, /webhook/supply-receipts, /webhook/supply-sales, /webhook/supply-suppliers and /webhook/supply-inventory accept identical JSON with a separate n8n header credential. n8n response shape may wrap items. Test routes /webhook-test/... work while listening in editor. See input and expected sample under examples/.

ERP integration boundary: direct CSV/interface mapping is an adapter responsibility. This repository does not connect to a real ERP or send supplier purchase orders. Documented local deployment only.
