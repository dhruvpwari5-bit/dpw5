#!/usr/bin/env bash
set -euo pipefail

echo "Deploying Karting Race Control to GCP..."

echo "1) Build container image"

docker build -t karting-race-control:latest .

cat <<'INFO'
Next steps (fill in with your GCP project details):
- Push image to Artifact Registry
- Deploy to Cloud Run or GKE
- Provision Cloud SQL (Postgres) and Memorystore (Redis)
- Configure HTTPS load balancer + Cloud CDN
INFO
