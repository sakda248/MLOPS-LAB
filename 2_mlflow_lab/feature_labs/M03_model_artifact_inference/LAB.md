# M03 — Log a Model and Reload It for Inference

**Learning goal:** Store a trained scikit-learn model in MLflow and load it using its MLflow model URI.

**Prerequisite:** Run all four scripts from B01 at least once, so `2_mlflow_lab/output/logistic.joblib` exists.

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

1. Load the model created in B01.
2. Log a model using MLflow 3 `name=`.
3. Reload that model from the returned model URI; compare predictions.


## Create `2_mlflow_lab/feature_labs/M03_model_artifact_inference/code/log_and_load_model.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Read the existing model and two example records.
from pathlib import Path
import os
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn

ROOT = Path(__file__).resolve().parents[4]
folder = ROOT / "2_mlflow_lab/output"
model = joblib.load(folder / "logistic.joblib")  # Trusted course artifact only.
examples = pd.read_csv(folder / "test.csv").drop(columns="outcome").head(2)
```

### Code block 2

```python
# STEP 2 - Save the model in MLflow and immediately load it back.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Feature_Labs")
with mlflow.start_run(run_name="model_save_and_load"):
    info = mlflow.sklearn.log_model(sk_model=model, name="student_classifier", input_example=examples)
    restored_model = mlflow.sklearn.load_model(info.model_uri)
    print("Model URI:", info.model_uri)
    print("Predictions:", restored_model.predict(examples).tolist())
```

## Run

```bash
python 2_mlflow_lab/feature_labs/M03_model_artifact_inference/code/log_and_load_model.py
```

## Observe

Find the logged model in the run and compare its URI with the local `logistic.joblib` file.

## Reflection

What is the difference between an MLflow model artifact and a registered model version?

**Troubleshooting:** Run from the workshop root; activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.
