#!/usr/bin/env bash
set -euo pipefail

echo "Deploying Karting Race Control to AWS..."

echo "1) Build container image"

docker build -t karting-race-control:latest .

cat <<'INFO'
Next steps (fill in with your AWS account details):
- Push image to ECR
- Provision ECS/Fargate or EKS
- Attach RDS PostgreSQL and Redis
- Configure ALB + ACM certs
INFO
