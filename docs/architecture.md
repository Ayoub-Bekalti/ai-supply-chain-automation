# Architecture and operational guarantees

```mermaid
flowchart LR
  S[Schedule or manual trigger] --> N[n8n inventory scan]
  E[ERP / API client] --> W[Authenticated n8n webhook]
  W --> A[FastAPI validation and transaction]
  N --> A
  A --> P[(PostgreSQL)]
  A --> F[Exponential smoothing and safety stock]
  F --> A
  A --> Q[Durable exception outbox]
  Q --> M[Optional SMTP]
  N --> R[n8n management report]
  R --> A
  A --> O[Optional local Ollama commentary]
  P --> D[Read-only control tower]
```

## Workflows

```mermaid
flowchart LR
  H[Hourly / manual] --> C[POST scans] --> X[POST notifications]
  T[24-hour / manual] --> F[POST scans] --> G[POST reports]
  P[Authenticated PO webhook] --> V[POST orders: validation and idempotent insert]
  R[Authenticated receipt webhook] --> I[POST receipts: atomic inventory increment]
  S[Authenticated demand webhook] --> U[POST sales: upsert observed day]
  M[Authenticated supplier master webhook] --> MS[POST suppliers: upsert master]
  Q[Authenticated stock snapshot webhook] --> QS[POST inventory: upsert snapshot]
```

The backend owns domain invariants, not the orchestration layer. A purchase order ID is a client-provided idempotency key. A repeat with identical content returns the recorded order; reuse with different content conflicts. A receipt updates order state and stock in one transaction. Duplicate receipts do not add inventory twice. Quantity represents whole-order receipt; partial delivery support intentionally excluded. Stock snapshot writes replace on-hand quantities; the ERP adapter must serialize authoritative stock snapshots with receipt events to avoid lost count adjustments. Sales are historical demand observations, not inventory decrements; stock quantities are snapshots and receipt increments, not an ERP inventory ledger.

Demand forecast: last 28 closed calendar days, at least seven known observations, exponential smoothing with alpha 0.35. Missing records are unknown, explicitly not assumed zero. Safety stock uses 1.65 times observed standard deviation times square root of supplier lead days; this is a heuristic near 95% service level under stationary independent demand assumptions, not a guarantee. Reorder threshold uses mean lead demand plus safety stock; target adds one week of expected demand. Incoming overdue orders excluded from position. Supplier metric is on-time received whole orders / received orders; open overdue orders shown separately. No false performance score for zero completed orders.

Outbox deduplicates kind + entity + UTC day. n8n HTTP retries up to three attempts for idempotent operations, with 2-second pause. SMTP claims are committed before sending; ambiguous deliveries marked review, and abrupt worker crashes leave a sending record requiring reconciliation. Do not retry SMTP blindly. Outbox and report snapshots persist across container restarts. Structured event logs omit payloads and secrets. n8n execution history errors support operator investigation. Model output never changes quantities or creates orders. Deterministic KPI summary remains authoritative.
