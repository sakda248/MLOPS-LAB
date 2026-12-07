# M05 — Model Registry and Candidate Alias (Optional)

**Learning goal:** Register a model, create a new version and assign the `candidate` alias using a supported MLflow tracking server.

**Prerequisite:** Start an MLflow server with a database-backed store (or use authorized DagsHub tracking); the default local `file:` store is not a good registry setup. Complete B01 training.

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

1. Start MLflow with SQLite or connect to DagsHub using your own credentials.
2. Log a model and register the resulting model URI.
3. Assign the alias `candidate` and load that alias for inference.


## Create `2_mlflow_lab/feature_labs/M05_registry_basics/code/register_candidate.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Connect to a model-registry-capable tracking server.
import os
from pathlib import Path
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

ROOT = Path(__file__).resolve().parents[4]
uri = os.getenv("MLFLOW_TRACKING_URI", "")
if not uri or uri.startswith("file:"):
    raise SystemExit("Set MLFLOW_TRACKING_URI to an MLflow server with a database store or DagsHub.")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Registry_Intro")
folder = ROOT / "2_mlflow_lab/output"
model = joblib.load(folder / "logistic.joblib")  # Trusted course artifact only.
sample = pd.read_csv(folder / "test.csv").drop(columns="outcome").head(2).astype("float64")
```

### Code block 2

```python
# STEP 2 - Register a new version; promote it to candidate, not champion.
model_name = "PIAS_Student_Candidate_Demo"
with mlflow.start_run(run_name="candidate_registration"):
    logged = mlflow.sklearn.log_model(sk_model=model, name="candidate_model", input_example=sample)
    version = mlflow.register_model(model_uri=logged.model_uri, name=model_name)
client = MlflowClient()
client.set_registered_model_alias(name=model_name, alias="candidate", version=version.version)
print("Registered version:", version.version)
print("Candidate URI:", f"models:/{model_name}@candidate")
print("Use the A03 lab for champion approval.")
```

## Run

```bash
python 2_mlflow_lab/feature_labs/M05_registry_basics/code/register_candidate.py
```

## Observe

A registered model has multiple versions; an alias is a movable pointer, not a new model file.

## Reflection

Why should the beginner lab assign `candidate` rather than automatically assign `champion`?

**Troubleshooting:** Run from the workshop root; activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.


## Use the same MLflow server as B01 (port 5000)

Do **not** start a second Tracking Server. Complete B01 first, keep its server running, and in a second terminal run:

```bash
cd ~/pias-mlops
source .venv11/bin/activate
export MLFLOW_TRACKING_URI="http://127.0.0.1:5000"
python 2_mlflow_lab/feature_labs/M05_registry_basics/code/register_candidate.py
```

The main server uses SQLite, which supports the Model Registry. With DagsHub instead, point `MLFLOW_TRACKING_URI` to your own authorized DagsHub repository and set its credentials.
