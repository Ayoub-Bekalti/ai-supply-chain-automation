#!/bin/sh
set -eu
# First-time setup only. CLI import inactive; owner configures webhook header credentials.
docker compose exec -T n8n n8n import:workflow --separate --input=/workflows
