# M01 — Experiment Runs, Parameters, Metrics and Tags

**Learning goal:** Run three real classification experiments with different values of C; learn how MLflow preserves each attempt.

**Prerequisite:** Complete B01 preprocessing first, so `2_mlflow_lab/output/train.csv` and `test.csv` exist.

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

1. Load the same train and test data for every run.
2. Change only the regularization parameter C; use a distinct MLflow run per setting.
3. Log the algorithm, C, Accuracy, F1, and a team tag; compare runs in the UI.


## Create `2_mlflow_lab/feature_labs/M01_runs_params_metrics/code/compare_hyperparams.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Read the same data for every experiment.
import pandas as pd
import mlflow
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, f1_score
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[4]
folder = ROOT / "2_mlflow_lab/output"
train = pd.read_csv(folder / "train.csv")
test = pd.read_csv(folder / "test.csv")
X_train, y_train = train.drop(columns="outcome"), train["outcome"]
X_test, y_test = test.drop(columns="outcome"), test["outcome"]
```

### Code block 2

```python
# STEP 2 - Log one MLflow run for each hyperparameter value.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Feature_Labs")

for c in (0.1, 1.0, 10.0):
    model = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=1000))
    model.fit(X_train, y_train)
    prediction = model.predict(X_test)
    with mlflow.start_run(run_name=f"logistic_C_{c}"):
        mlflow.log_param("algorithm", "LogisticRegression")
        mlflow.log_param("C", c)
        mlflow.log_metric("accuracy", accuracy_score(y_test, prediction))
        mlflow.log_metric("f1", f1_score(y_test, prediction))
        mlflow.set_tag("lesson", "M01")
    print("Completed run for C =", c)
```

## Run

```bash
python 2_mlflow_lab/feature_labs/M01_runs_params_metrics/code/compare_hyperparams.py
```

## Observe

In the MLflow UI, compare three runs; the value of C changes but the test set stays fixed.

## Reflection

Why does a new run represent a different attempt, while an experiment groups related attempts?

**Troubleshooting:** Run from the workshop root; activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.
