# Troubleshooting

| Symptom | Action |
|---|---|
| DB unhealthy | docker compose logs db; verify PG password and persistent volume credentials |
| API returns 401 | INTERNAL_API_TOKEN in API and n8n must match; regenerate .env if too short |
| Webhook 401/missing credential | Create HTTP Header Auth credential in n8n and select it on every webhook node |
| Webhook 404 | Activate workflow or listen for test webhook and use correct URL |
| n8n import fails | inspect CLI logs; verify image tag and workflow node schema; import individual JSON from UI |
| No inventory | docker compose exec api python -m app.seed on demo only |
| No AI report | Ollama URL reachable from container? model pulled? check API logs; deterministic fallback is shown |
| No outbound email | SMTP disabled by default; review outbox; check port, TLS and credentials |
| Alert stuck sending/review | reconcile with mail server; do not blindly resend |
| Forecast insufficient_history | provide at least seven observed daily demand records (explicit zeros supported) |
| Outdated data | restart scan schedule or run manually |
