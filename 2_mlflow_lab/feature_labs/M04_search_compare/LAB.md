# M04 — Find and Rank Experiment Runs with the Python API

**Learning goal:** Use `MlflowClient` to query run history instead of manually opening each run.

**Prerequisite:** Run M01 first to create at least three runs with an F1 metric.

**Run all commands from the workshop root**, the directory containing `1_setup` through `6_material`.

## One-copy setup (Terminal B)

Complete B01 preprocessing first and leave the SQLite-backed MLflow server running in **Terminal A** (`bash 2_mlflow_lab/code/start_mlflow_server.sh` from the workshop root). Start the server **only once**.

```bash
# STEP 1 — Activate the existing Python 3.11 workshop environment
cd ~/pias-mlops
source .venv11/bin/activate

# STEP 2 — Install MLflow Lab dependencies if not already installed
python -m pip install -r 2_mlflow_lab/requirements-base.txt
python -m pip install -r 2_mlflow_lab/requirements-mlflow.txt

# STEP 3 — Send all runs to the single B01 Tracking Server
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
```

Follow the **Run** section below for this mini-lab's Python command. M01–M05 share the same MLflow server and database.

## Why this feature matters

This mini-lab focuses on one tool capability. It uses the existing full `preprocess → train → evaluate → predict` project; it does not replace that workflow.

## Steps

1. Locate the experiment by name.
2. Retrieve runs sorted by F1 score.
3. Print each run ID, C, F1 and Accuracy.


## Create `2_mlflow_lab/feature_labs/M04_search_compare/code/search_runs.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Connect to the tracking store and locate the experiment.
import os
from pathlib import Path
import mlflow
from mlflow.tracking import MlflowClient

ROOT = Path(__file__).resolve().parents[4]
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
experiment = mlflow.get_experiment_by_name("PIAS_MLflow_Feature_Labs")
if experiment is None:
    raise SystemExit("Run M01 first to create the experiment.")
```

### Code block 2

```python
# STEP 2 - Rank measured runs using MLflowClient.
client = MlflowClient()
runs = client.search_runs([experiment.experiment_id], order_by=["metrics.f1 DESC"], max_results=20)
for run in runs:
    if "f1" in run.data.metrics:
        print(run.info.run_id[:8], "C=", run.data.params.get("C", "-"),
              "F1=", round(run.data.metrics["f1"], 3),
              "Accuracy=", round(run.data.metrics.get("accuracy", 0.0), 3))
```

## Run

```bash
python 2_mlflow_lab/feature_labs/M04_search_compare/code/search_runs.py
```

## Observe

Sort runs by measured F1, then decide whether the highest F1 is meaningful for this classification task.

## Reflection

Why should you compare experiments using the same test data and metric definitions?

**Troubleshooting:** Run from the workshop root; activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.
