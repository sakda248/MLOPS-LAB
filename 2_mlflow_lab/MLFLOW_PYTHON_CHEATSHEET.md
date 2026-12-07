# MLflow Python Cheat Sheet — PIAS MLOps Workshop

**Level:** B01 (basics) → A02 (registry) → A03 (champion) → A04 (teams)  
**Learning idea:** Data → Train model → Record experiment → Compare → Register → Predict.

This is a **practical reference for the workshop's MLflow 3.x Python APIs**, not an exhaustive listing of every MLflow API. Each command below explains **what it does** and **when to use it**. Examples use the synthetic Student Pass/Fail project.

## 0. Install, working directory, and where data goes

Run shell commands from the **workshop root** (which contains `2_mlflow_lab/` and `2_mlflow_lab/`).

```bash
python -m pip install -r 2_mlflow_lab/requirements-base.txt
python -m pip install -r 2_mlflow_lab/requirements-mlflow.txt
python -c "import mlflow; print(mlflow.__version__)"
```

Two tracking destinations:

```python
import mlflow

# Local file-backed tracking, suitable for the first lab.
mlflow.set_tracking_uri("http://127.0.0.1:5000")

# Remote tracking: use this only after configuring your own credentials.
mlflow.set_tracking_uri("https://dagshub.com/sakda.loet/SakdaRepo.mlflow")
```

The basic lab uses `http://127.0.0.1:5000` by default. Start the B01 SQLite-backed server first; no DagsHub account is needed for local practice.

## 1. The first 12 MLflow calls to learn

| Python call | What it does | Use it when |
|---|---|---|
| `import mlflow` | Import tracking APIs | Starting any MLflow script |
| `mlflow.set_tracking_uri(uri)` | Select local or remote tracking server | Before experiment operations |
| `mlflow.get_tracking_uri()` | Show the active tracking destination | Checking a mistaken URI |
| `mlflow.set_experiment("PIAS_Lab")` | Select/create an experiment | Grouping related experiments |
| `mlflow.start_run(run_name="logistic")` | Create an experiment run | Tracking one training attempt |
| `mlflow.log_param("algorithm", "logistic")` | Record one input setting | Storing hyperparameters and choices |
| `mlflow.log_params({"seed": 42, "max_iter": 1000})` | Record many settings | Recording a reproducible configuration |
| `mlflow.log_metric("f1", 0.78)` | Record one numeric result | Evaluating a model |
| `mlflow.log_metrics({"accuracy": 0.8, "f1": 0.78})` | Record many scores | Comparing several models |
| `mlflow.set_tag("team", "team01")` | Add searchable label | Team competitions and audit labels |
| `mlflow.log_artifact("reports/metrics.json")` | Upload one output file | Saving evaluation artifacts |
| `mlflow.end_run()` | Manually close an active run | Only if not using `with start_run()` |

**Preferred pattern:** `with mlflow.start_run(...)` automatically closes the run.

```python
import mlflow

mlflow.set_experiment("PIAS_Quick_Start")
with mlflow.start_run(run_name="first_experiment"):
    mlflow.log_param("algorithm", "logistic")
    mlflow.log_metric("accuracy", 0.80)  # Example value, not measured here
    mlflow.set_tag("lab", "B01")
```

## 2. Run management and experiment search

| Python call | Why / when |
|---|---|
| `mlflow.active_run()` | Inspect a run currently open in this Python process |
| `mlflow.start_run(nested=True)` | Log a child run under an active parent run |
| `mlflow.get_run(run_id)` | Read a known run, including metrics and parameters |
| `mlflow.search_runs(experiment_names=["PIAS_Lab"])` | Get a pandas DataFrame of comparable runs |
| `mlflow.search_experiments()` | List experiments visible on the tracking server |
| `mlflow.get_experiment_by_name("PIAS_Lab")` | Find an experiment's ID/details |
| `mlflow.set_tags({"student": "A", "dataset_rev": "data-v1"})` | Record several traceability labels |
| `mlflow.log_metric("loss", 0.24, step=3)` | Track a metric across training steps |
| `mlflow.log_text("Approved for review", "notes/review.txt")` | Save short text as an artifact |
| `mlflow.log_dict({"approved": False}, "notes/review.json")` | Save a Python dictionary as JSON |
| `mlflow.log_artifacts("reports", artifact_path="reports")` | Upload a directory of output files |
| `mlflow.log_table(table_df, artifact_file="tables/results.json")` | Save a pandas DataFrame as a table artifact |

```python
import mlflow

runs = mlflow.search_runs(experiment_names=["PIAS_Student_Classification"])
if not runs.empty:
    columns = [x for x in ["run_id", "tags.mlflow.runName", "metrics.f1"] if x in runs]
    print(runs[columns].head())
```

To inspect a run **without changing its status**, use `mlflow.get_run(run_id)` or `MlflowClient.get_run(run_id)`.

## 3. Dataset logging — connect data to a model run

| Python call | Why / when |
|---|---|
| `mlflow.data.from_pandas(df, name="student_train", targets="outcome")` | Create metadata for a pandas dataset |
| `mlflow.log_input(dataset, context="training")` | Attach the dataset to the current training run |
| `mlflow.log_input(dataset, context="testing")` | Identify test data used for evaluation |
| `mlflow.log_param("dataset_revision", "data-v1")` | Record the Git/DVC tag that identifies a dataset version |

```python
import mlflow
import pandas as pd

train = pd.read_csv("2_mlflow_lab/data/raw/data.csv")
with mlflow.start_run(run_name="dataset_example"):
    dataset = mlflow.data.from_pandas(
        train,
        source="2_mlflow_lab/data/raw/data.csv",
        name="student_data",
        targets="outcome",
    )
    mlflow.log_input(dataset, context="training_source")
    mlflow.log_param("dataset_revision", "current-working-copy")
```

**Important:** A DVC `push` does not populate MLflow's **Datasets** tab. Dataset metadata is attached to an MLflow **run** through `log_input`. A registered model page may expose that lineage differently from the source run.

## 4. Model logging and inference

| Python call | Why / when |
|---|---|
| `mlflow.sklearn.log_model(sk_model=model, name="model")` | Store a fitted scikit-learn model in an MLflow run |
| `mlflow.sklearn.autolog()` | Automatically log supported scikit-learn settings/metrics |
| `mlflow.models.infer_signature(X, predictions)` | Describe the input/output contract of a model |
| `mlflow.pyfunc.load_model(model_uri)` | Load a model through MLflow's generic prediction interface |
| `mlflow.sklearn.load_model(model_uri)` | Load an MLflow model using scikit-learn flavor |
| `mlflow.register_model(model_uri, "PIAS_Model")` | Register an already logged model (server registry required) |

```python
import mlflow
import mlflow.sklearn

# 'model', 'X_test' and 'predictions' must already exist.
with mlflow.start_run(run_name="log_trained_model"):
    signature = mlflow.models.infer_signature(X_test, predictions)
    info = mlflow.sklearn.log_model(
        sk_model=model,
        name="model",              # MLflow 3.x style
        signature=signature,
        input_example=X_test.head(2),
    )
    print("Model URI:", info.model_uri)

# Load the exact logged model later (after closing the run):
loaded = mlflow.pyfunc.load_model(info.model_uri)
print(loaded.predict(X_test.head(2)))
```

For the **complete working script**, use `2_mlflow_lab/LAB.md`. The snippet above assumes a model has already been fitted; it is a reference for the logging step.

## 5. Model Registry — multiple models, versions, champion

A Model Registry is different from the experiment run history: a registered model has a **name**, multiple **versions**, and optional **aliases**. Registering and promoting may require write permissions.

| Python call | What it does |
|---|---|
| `mlflow.sklearn.log_model(model, name="model", registered_model_name="PIAS_Logistic")` | Log a trained model **and** register it under a name |
| `mlflow.register_model(model_uri, "PIAS_Logistic")` | Register an existing logged model URI |
| `mlflow.search_registered_models()` | Browse registered model names |
| `mlflow.search_model_versions(filter_string="name='PIAS_Logistic'")` | Browse versions under one model name |
| `mlflow.pyfunc.load_model("models:/PIAS_Logistic/1")` | Load a specific registered version |
| `mlflow.pyfunc.load_model("models:/PIAS_Logistic@champion")` | Load the version labeled `champion` |
| `mlflow.set_registry_uri(uri)` | Select an alternative registry server (usually same as tracking) |

```python
from mlflow.tracking import MlflowClient

client = MlflowClient()
client.search_registered_models()
client.search_model_versions("name='PIAS_Logistic'")
client.get_registered_model("PIAS_Logistic")
client.get_model_version("PIAS_Logistic", "1")
client.get_model_version_by_alias("PIAS_Logistic", "champion")

# Instructor-only action: explicitly approve and choose version 1.
# client.set_registered_model_alias("PIAS_Logistic", "champion", "1")
```

**Prefer aliases over older MLflow registry stages** (`Staging`, `Production`) because those stage APIs are deprecated. Never promote automatically based only on one metric.

## 6. `MlflowClient` — direct operations on existing runs

| Python call | Why / when |
|---|---|
| `MlflowClient(tracking_uri=uri)` | Make a client for a specific server |
| `client.search_experiments()` | List experiments on that server |
| `client.search_runs(experiment_ids=["1"])` | Retrieve individual run objects |
| `client.get_run(run_id)` | Inspect an existing run |
| `client.log_metric(run_id, "f1", 0.83)` | Add a score to an existing run **without reopening it** |
| `client.log_artifact(run_id, "reports/metrics.json")` | Add a file to an existing run |
| `client.set_model_version_tag(name, version, "reviewed", "yes")` | Record approval/review metadata |
| `client.set_registered_model_alias(name, "champion", version)` | Point champion to a selected version |
| `client.delete_registered_model_alias(name, "champion")` | Remove an alias (use carefully) |
| `client.get_model_version_by_alias(name, "champion")` | Inspect which version the alias points to |

```python
from mlflow.tracking import MlflowClient
client = MlflowClient(tracking_uri=mlflow.get_tracking_uri())
# Reuse a real ID saved during training; don't reopen a completed run.
# client.log_metric("EXISTING_RUN_ID", "test_f1", 0.82)
```

**DagsHub 403 troubleshooting:** If `mlflow.start_run(run_id=old_id)` fails at `/runs/update`, try `MlflowClient.log_metric` and `log_artifact` for evaluation instead. A 403 on logging still means credentials or permissions need checking.

## 7. End-to-end example: run the included B01 lab

```bash
# From workshop root; after installing requirements:
python 2_mlflow_lab/code/preprocess.py
python 2_mlflow_lab/code/train.py
python 2_mlflow_lab/code/evaluate.py
python 2_mlflow_lab/code/predict.py

# View locally logged experiments; use an SSH tunnel to port 5000 on EC2:
bash 2_mlflow_lab/code/start_mlflow_server.sh  # Run from workshop root in Terminal A
```

For the **Guided** ZIP, first follow `2_mlflow_lab/LAB.md` and create `code/preprocess.py`, `code/train.py`, `code/evaluate.py`, and `code/predict.py` by copying their blocks.

### Common mistakes

- `mlflow.start_run()` must be inside the intended experiment; call `set_experiment` first.
- `mlflow.log_input` describes data lineage; it does **not** version the CSV. Use DVC for dataset versions.
- `mlflow.log_model` requires a **fitted** model; `mlflow.pyfunc.load_model` is for inference.
- MLflow `run_id`, registered **model name**, and registry **version** are different identifiers.
- `file://` tracking may be sufficient for the first local lab, but for team registry features use an appropriate tracking server such as DagsHub.
- Git token storage, MLflow auth, and DVC remote auth are separate.

## Reference documentation

- [MLflow Python API](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.html)
- [MLflow Tracking API](https://mlflow.org/docs/latest/tracking/tracking-api/)
- [MLflow Scikit-Learn API](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.sklearn.html)
- [MLflow Model Registry](https://mlflow.org/docs/latest/ml/model-registry/workflow/)
- [MLflow Client](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.client.html)
