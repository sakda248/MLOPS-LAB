#!/usr/bin/env bash

set -euo pipefail

# STEP 1 - Set workshop root and Python environment.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

source "$ROOT/.venv11/bin/activate"

# STEP 2 - Detect EC2 public IP.
TOKEN=$(curl -fsS --max-time 5 -X PUT \
  http://169.254.169.254/latest/api/token \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")

PUBLIC_IP=$(curl -fsS --max-time 5 \
  -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/public-ipv4)

# STEP 3 - Configure browser access.
ALLOWED_HOSTS="localhost:*,127.0.0.1:*,${PUBLIC_IP}:*"
CORS_ORIGINS="http://localhost:5000,http://127.0.0.1:5000,http://${PUBLIC_IP}:5000"

echo "MLflow UI: http://${PUBLIC_IP}:5000"
echo "Allowed hosts: ${ALLOWED_HOSTS}"
echo "CORS origins: ${CORS_ORIGINS}"

# STEP 4 - Start MLflow server.
exec python -m mlflow server \
  --backend-store-uri "sqlite:///${ROOT}/2_mlflow_lab/mlflow.db" \
  --artifacts-destination "${ROOT}/2_mlflow_lab/artifacts" \
  --host 0.0.0.0 \
  --port 5000 \
  --allowed-hosts "$ALLOWED_HOSTS" \
  --cors-allowed-origins "$CORS_ORIGINS"