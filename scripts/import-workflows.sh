#!/bin/sh
set -eu
# First-time setup only. Stop any running server before a CLI import.
# This intentionally interrupts n8n; repeat imports may create duplicates.
docker compose up -d --wait db api
docker compose stop n8n
docker compose run --rm --no-deps --entrypoint n8n n8n import:workflow --separate --input=/workflows
docker compose up -d --wait --wait-timeout 240 n8n
