# Security, monitoring and recovery

- Generate unique random passwords and API token (openssl rand -hex 32); never commit .env or exported credentials.
- n8n and dashboard bind to 127.0.0.1. No unprotected public access; dashboard is deliberately local-only and read-only. Add SSO/authentication and TLS at a reverse proxy before exposing either; replace insecure local cookies for HTTPS. Keep ports private.
- Header authentication on inbound n8n webhooks is mandatory; create a separate strong secret. API token is server-side; environment access enabled for trusted owner-authored n8n workflows only. For multi-user systems replace this with least-privilege stored HTTP header credentials. Do not allow arbitrary workflow authors.
- PostgreSQL SQL parameters are bound; output HTML escaped; validated inputs. Database owner role is local quickstart, split n8n and service roles before production. Configure backup, rotation and retention. Use external secret manager in production.
- Run health probe and inspect n8n Executions and docker compose logs api. Alert statuses pending/sending/review/sent are visible. SMTP review requires checking provider delivery logs before manual requeue. Never assume sending is failed.
- Ollama model commentary is advisory only. Treat documents and supplier names as untrusted and do not send confidential data to external cloud models. This implementation uses only explicit configured URL.
- Production-scale requirements not validated here: load, multi-node failover, backup restore, identity provider, ERP permissions, retention policies, SMTP provider behavior. Keep the system loopback-only until these are assessed.
