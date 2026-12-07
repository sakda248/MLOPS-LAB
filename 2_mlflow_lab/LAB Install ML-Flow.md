# B01 — MLflow: a complete, minimal classification pipeline

**Goal:** Preprocess → Train two models → Evaluate → Predict, then compare MLflow Runs in the browser.

Every command below runs from the **workshop root** (`~/pias-mlops`), except the SSH command on your laptop. Keep the two-setup-terminal roles clear.

## Step 0 — One-copy MLflow installation (workshop root)

```bash
# STEP 1 — Create and activate the workshop environment
cd ~/pias-mlops
[ -d .venv11 ] || python3.11 -m venv .venv11
source .venv11/bin/activate
python -m pip install --upgrade pip

# STEP 2 — Install only this lab's requirements
python -m pip install -r 2_mlflow_lab/requirements-base.txt
python -m pip install -r 2_mlflow_lab/requirements-mlflow.txt

# STEP 3 — Verify and select the shared SQLite-backed MLflow server
python --version
mlflow --version
```

Install once. For new terminals, activate `.venv11` again. Start the Tracking Server in **Terminal A** below; keep it running while **Terminal B** executes the pipeline.

## Step 1 — Start the MLflow server (Terminal A)

MLflow can also write directly to SQLite without a server, but this workshop deliberately uses one HTTP Tracking Server so everyone can see Runs and Models in a browser. New MLflow releases no longer recommend the old `file:///.../mlruns` tracking backend. Use SQLite instead.

In Guided, create `2_mlflow_lab/code/start_mlflow_server.sh`. In Ready, run the existing file. Its complete code is:

```bash
#!/usr/bin/env bash
# Start one local MLflow Tracking Server for the whole Basic MLflow Lab.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p 2_mlflow_lab/artifacts
if ! python -c "import mlflow" >/dev/null 2>&1; then
  echo "Activate .venv11 and run: python -m pip install -r 2_mlflow_lab/requirements-mlflow.txt" >&2
  exit 1
fi
exec python -m mlflow server \
  --backend-store-uri "sqlite:///$(pwd)/2_mlflow_lab/mlflow.db" \
  --artifacts-destination "$(pwd)/2_mlflow_lab/artifacts" \
  --host 0.0.0.0 --port 5000
```

In the first code-server terminal:

```bash
source .venv11/bin/activate
bash 2_mlflow_lab/code/start_mlflow_server.sh
```

**Leave Terminal A running** during the lab. `Ctrl+C` stops the server. To check it from a new terminal:

.