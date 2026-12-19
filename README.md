# AI Supply Chain & Logistics Automation

**Inventory intelligence · procurement orchestration · operational decision support**

[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF)](.github/workflows/ci.yml) ![n8n](https://img.shields.io/badge/n8n-3.6.8-EA4B71) ![Python](https://img.shields.io/badge/Python-3.12-3776AB) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1) ![License](https://img.shields.io/badge/License-MIT-green)

A self-hosted portfolio reference architecture by Ayoub Bekalti, combining process engineering, forecasting, QA and workflow automation. Designed for a realistic small-company inventory control tower, with synthetic fixtures and a human-operated procurement boundary.

![Actual dashboard screenshot captured from the running local demo](docs/dashboard.png)

## Features

| Capability | Implementation |
|---|---|
| Inventory monitoring | scheduled n8n scan; dashboard snapshots |
| Demand forecasts | deterministic exponential smoothing and lead-time safety stock |
| Supplier performance | on-time receipt rate and overdue PO count |
| PO processing | authenticated webhooks, typed validation, replay-safe order ID |
| Goods receipt | transaction updates stock and receipt state exactly once |
| Low stock / exception alerts | persistent deduplicated outbox, optional SMTP delivery |
| Management report | authoritative KPI summary; optional Ollama commentary with fallback |
| Audit and monitoring | persistent data, status board, health endpoint and service logs |

```mermaid
flowchart LR
  N[n8n triggers/webhooks] --> A[FastAPI domain services]
  A --> DB[(PostgreSQL)]
  A --> F[Forecasting]
  A --> AI[Optional local Ollama]
  A --> Q[Exception outbox]
  Q --> SMTP[Optional SMTP]
  DB --> D[Control tower dashboard]
```

## Local deployment with Docker

Prerequisites: Docker Engine and Compose v2, about 2 GB RAM without LLM. n8n uses its own fair-code license; project source is MIT. Sample data is synthetic.

1. Copy `.env.example` to `.env`. Replace password, token and encryption key with distinct long random values (`openssl rand -hex 32`).
2. Start database and API: `docker compose up -d --build --wait db api`.
3. Demo only: `docker compose exec api python -m app.seed`.
4. Run `sh scripts/import-workflows.sh` once. The helper uses offline CLI import against the shared database, then starts n8n and waits for readiness; it deliberately stops any existing n8n server. Visit http://localhost:5678 and create the local owner account. Alternatively, start n8n separately with `docker compose up -d --wait n8n`, then import JSON through the editor instead (do not use both methods).
5. For the five webhook workflows, create an n8n HTTP Header Auth credential named **Supply Inbound Header** containing name `X-Webhook-Key` and your own random value. Select it on each webhook node. Do not share that secret. Observe imported workflows in editor, and publish/activate only after testing.
6. Run inventory scan and report manually, then enable schedules. Visit http://localhost:8000 for dashboard and /docs for interactive API reference.

```sh
# Load .env for local authenticated curl:
set -a; . ./.env; set +a
curl --fail -X POST http://localhost:8000/v1/scans -H "X-API-Key: $INTERNAL_API_TOKEN"
curl --fail -X POST http://localhost:8000/v1/reports -H "X-API-Key: $INTERNAL_API_TOKEN"
curl --fail -X POST http://localhost:8000/v1/orders -H "X-API-Key: $INTERNAL_API_TOKEN" -H "Content-Type: application/json" -d @examples/sample-order.json
```

Workflows are native JSON under `workflows/`. HTTP request nodes call Compose service DNS (`api:8000`), not localhost. Version pin: Compose uses 3.6.8, verified release/tag by portfolio build review. The npm registry separately advertised stable 2.49.9, which is not the Compose pin. Override `N8N_VERSION` only after testing.

### Optional real AI and alerts

Install Ollama on a reachable private host, pull `qwen2.5:3b`, configure `OLLAMA_URL` and model in .env, restart API. No API key required for a private local model. Configure SMTP host, port, user, password, sender and recipient; service requires STARTTLS and SMTP is disabled by default. AI commentary is clearly labeled, not an authority for operational actions. Without Ollama, management report remains a deterministic KPI summary, not an AI report. Without SMTP, inspect persistent outbox.

### Lightweight test/demo (without Docker)

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export INTERNAL_API_TOKEN="$(openssl rand -hex 32)"
export SQLITE_PATH=/tmp/supply-demo.db
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000
# separate shell with same token: call scans/reports above
python -m unittest discover -s tests -v
```

SQLite is intentionally used only for the lightweight demo and isolated tests. PostgreSQL is the Compose deployment database.

## Verification and release

- Local API integration and unit tests exercise authorization, forecasts, idempotency, input validation, report fallback, outbox deduplication and workflow graph references.
- CI tests Python and regenerates workflow exports; Docker smoke job builds services, imports and executes a workflow via an offline n8n CLI, starts the server only after the CLI exits and exercises API against PostgreSQL.
- The build environment had no Docker executable; actual Docker/n8n 3.6.8 runtime, PostgreSQL, Ollama model inference and SMTP delivery are not represented as locally verified. See CI results after publication.
- No live supplier order is sent or committed by the agent. This system records internal PO and receipt events; ERP/supplier integration would require a separately authorized adapter.

## Capturing real workflow screenshots

Open the imported workflows in the n8n editor and use your browser screenshot feature. The [workflow diagrams](docs/architecture.md) are architecture illustrations, not claimed editor screenshots. The dashboard screenshot above was captured from the actual running SQLite-backed demo. The imported workflow is also shown in a native n8n 2.49.9 editor capture below; a dashboard capture script is included. Install Playwright (`pip install playwright && playwright install chromium`), run the demo and use `python scripts/capture_dashboard.py` to produce the real screenshot. CI also captures the dashboard as an artifact.

## Technical documentation

[Architecture and workflow diagrams](docs/architecture.md) · [API](docs/api.md) · [Security](docs/security.md) · [Troubleshooting](docs/troubleshooting.md)

For interviews, demonstrate a low-stock detection, duplicate PO replay, receipt transaction and refreshed dashboard. Discuss explicit limitations: forecast assumptions, missing observations, SMTP reconciliation, trusted workflow authors and ERP boundaries.

### Workflow visualization

![Workflow topology rendered directly from the importable workflow JSON](docs/workflow-topology.png)

This screenshot is from a documentation viewer generated from actual node positions and connections, not the n8n editor. Reproduce it with `python scripts/capture_workflows.py` after installing Playwright and Chromium.

[Build verification evidence](docs/verification.md)

### Native n8n editor preview

![Imported workflow in the local n8n editor](docs/n8n-editor.png)

Actual capture from an isolated n8n 2.49.9 instance after importing this repository’s workflow. No external credentials or personal data were loaded. Compose targets 3.6.8; see verification notes.
