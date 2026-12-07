# M02 — Dataset Lineage and Run Artifacts

**Learning goal:** Attach both datasets and a human-readable report to a single MLflow run.

**Prerequisite:** Complete B01 preprocessing before running this lab.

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

1. Read the actual training and test data.
2. Record dataset names, schema and digests with `mlflow.log_input()`.
3. Upload a text report as an artifact and inspect the UI.


## Create `2_mlflow_lab/feature_labs/M02_datasets_artifacts/code/log_dataset_artifact.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Prepare two datasets and a short report.
from pathlib import Path
import os
import pandas as pd
import mlflow

ROOT = Path(__file__).resolve().parents[4]
output = ROOT / "2_mlflow_lab/output"
train_path = output / "train.csv"
test_path = output / "test.csv"
train = pd.read_csv(train_path)
test = pd.read_csv(test_path)
report = output / "dataset_report.txt"
report.write_text(f"Training rows: {len(train)}\nTest rows: {len(test)}\n")
```

### Code block 2

```python
# STEP 2 - Record dataset lineage and the report artifact.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Feature_Labs")
with mlflow.start_run(run_name="datasets_and_report"):
    train_input = mlflow.data.from_pandas(train, source=str(train_path), name="student_train", targets="outcome")
    test_input = mlflow.data.from_pandas(test, source=str(test_path), name="student_test", targets="outcome")
    mlflow.log_input(train_input, context="training")
    mlflow.log_input(test_input, context="testing")
    mlflow.log_artifact(str(report), artifact_path="reports")
    mlflow.log_metric("train_rows", len(train))
print("Dataset inputs and report logged.")
```

## Run

```bash
python 2_mlflow_lab/feature_labs/M02_datasets_artifacts/code/log_dataset_artifact.py
```

## Observe

Open the run: compare the Datasets tab with the Artifacts tab. The former is metadata, not a DVC upload.

## Reflection

Why does logging the CSV as an input not replace a DVC remote?

**Troubleshooting:** Run from the workshop root; activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.
