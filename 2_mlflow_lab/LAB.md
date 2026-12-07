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
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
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

```bash
curl -fsS http://127.0.0.1:5000/health
```

If port 5000 is already in use, inspect it with `sudo ss -ltnp | grep ':5000'` before starting another server. **Do not start a second MLflow server for M05.**

## Step 2 — Open MLflow UI

For direct temporary lab access, allow TCP/5000 from your own IP only and open `http://YOUR_EC2_PUBLIC_IP:5000`. MLflow is not authenticated in this lab. Prefer the following SSH tunnel from your laptop:

```bash
ssh -i aws-key.pem -L 5000:127.0.0.1:5000 ec2-user@YOUR_EC2_PUBLIC_IP
```

Open `http://localhost:5000`. The training scripts connect to `http://127.0.0.1:5000` on EC2; this is the same server as the UI.

## Step 3 — Build the four Python files

In **Guided**, create each file in `2_mlflow_lab/code/` and append the blocks in order. The solution files match the Markdown. In **Ready**, inspect the already-written scripts and run them.

### `2_mlflow_lab/code/preprocess.py`

**Purpose:** Read the synthetic dataset and split training from held-out testing.

**Code block 1:**

```python
# STEP 1 - Load the shared dataset.
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[2]
data = pd.read_csv(ROOT / "2_mlflow_lab/data/raw/data.csv")
```

**Code block 2:**

```python
# STEP 2 - Save the same held-out test set for both algorithms.
train, test = train_test_split(data, test_size=0.25, random_state=42, stratify=data["outcome"])
out = ROOT / "2_mlflow_lab/output"
out.mkdir(exist_ok=True)
train.to_csv(out / "train.csv", index=False)
test.to_csv(out / "test.csv", index=False)
print("Train:", len(train), "Test:", len(test))
```

*What to notice:* The split is deterministic, and both algorithms share one test set.

### `2_mlflow_lab/code/train.py`

**Purpose:** Train Logistic Regression and Random Forest, and log data + models to MLflow.

**Code block 1:**

```python
# STEP 1 - Load training data and define two models.
from pathlib import Path
import json
import os
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn
from mlflow.models import infer_signature
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
out = ROOT / "2_mlflow_lab/output"
train = pd.read_csv(out / "train.csv")
test = pd.read_csv(out / "test.csv")
features = train.columns.drop("outcome")
train[features] = train[features].astype("float64")
test[features] = test[features].astype("float64")
X, y = train[features], train["outcome"]
models = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "forest": RandomForestClassifier(n_estimators=50, random_state=42),
}
```

**Code block 2:**

```python
# STEP 2 - Track each model, its data, and a signature through MLflow.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Basic")
runs = {"tracking_uri": uri}
for name, model in models.items():
    with mlflow.start_run(run_name=name) as run:
        model.fit(X, y)
        mlflow.log_param("algorithm", name)
        mlflow.log_input(mlflow.data.from_pandas(train, name="train", targets="outcome"), context="training")
        mlflow.log_input(mlflow.data.from_pandas(test, name="test", targets="outcome"), context="testing")
        example = X.head(3)
        signature = infer_signature(example, model.predict(example))
        mlflow.sklearn.log_model(
            sk_model=model, name="model", input_example=example, signature=signature
        )
        joblib.dump(model, out / f"{name}.joblib")
        runs[name] = run.info.run_id
        print(name, "run:", run.info.run_id)
(out / "runs.json").write_text(json.dumps(runs, indent=2))
```

*What to notice:* Inputs are converted to float so an MLflow model signature can tolerate future numeric missing-value representations; the target stays 0/1.

### `2_mlflow_lab/code/evaluate.py`

**Purpose:** Evaluate the saved models and log metrics to their existing Runs.

**Code block 1:**

```python
# STEP 1 - Load two saved models and a held-out test dataset.
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from mlflow.tracking import MlflowClient

ROOT = Path(__file__).resolve().parents[2]
out = ROOT / "2_mlflow_lab/output"
test = pd.read_csv(out / "test.csv")
features = test.columns.drop("outcome")
test[features] = test[features].astype("float64")
runs = json.loads((out / "runs.json").read_text())
client = MlflowClient(tracking_uri=runs["tracking_uri"])
results = {}
```

**Code block 2:**

```python
# STEP 2 - Log accuracy and F1 to the existing MLflow runs.
for name in ("logistic", "forest"):
    model = joblib.load(out / f"{name}.joblib")  # Only load trusted lab models.
    pred = model.predict(test[features])
    scores = {"accuracy": accuracy_score(test["outcome"], pred),
              "f1": f1_score(test["outcome"], pred)}
    for metric, value in scores.items():
        client.log_metric(runs[name], metric, float(value))
    results[name] = {k: round(float(v), 3) for k, v in scores.items()}
(out / "metrics.json").write_text(json.dumps(results, indent=2))
print(results)
```

*What to notice:* Avoid reopening a finished remote run with `start_run(run_id=...)`.

### `2_mlflow_lab/code/predict.py`

**Purpose:** Load a saved model and predict one new student record.

**Code block 1:**

```python
# STEP 1 - Load a saved local model.
from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
model = joblib.load(ROOT / "2_mlflow_lab/output/logistic.joblib")  # Trusted workshop file.
```

**Code block 2:**

```python
# STEP 2 - Predict a new record using the same feature types.
student = pd.DataFrame([{"study_hours_weekly": 12, "attendance_pct": 90,
    "assignments_completed_pct": 85, "practice_quiz_avg": 78}]).astype("float64")
print("Predicted outcome:", int(model.predict(student)[0]))
```

*What to notice:* Match feature names and numeric input types with the training contract.

## Step 4 — Run the pipeline (Terminal B)

Open **another terminal** in code-server, while Terminal A keeps MLflow running:

```bash
cd ~/pias-mlops
source .venv11/bin/activate
export MLFLOW_TRACKING_URI="http://127.0.0.1:5000"
python 2_mlflow_lab/code/preprocess.py
python 2_mlflow_lab/code/train.py
python 2_mlflow_lab/code/evaluate.py
python 2_mlflow_lab/code/predict.py
```

In the browser UI, open experiment `PIAS_MLflow_Basic`, inspect the two Runs, review the logged training/test datasets and model signatures, and compare Accuracy and F1.

**Expected warning:** MLflow may report integer missing-value schema warnings about the binary `outcome` column when logging dataset inputs. This is not a training failure. The model's input features are cast to float and its signature is explicitly logged.

## Step 5 — Explore the feature labs

Continue to [`FEATURE_LABS.md`](FEATURE_LABS.md): M01–M05 use the **same running MLflow server**. Keep the terminal and port 5000 active throughout the exercises.

## Learning questions

- Why does one MLflow Experiment contain two separate Runs?
- Why should both models use the same held-out test set?
- What is the difference between a model file, MLflow Model Signature, and Registered Model Version?
- Why does `mlflow.set_tracking_uri()` point to port 5000 instead of `mlruns/`?

## Troubleshooting

- **`filesystem tracking backend ... maintenance mode`**: remove the old `file:///.../mlruns` URI and start the SQLite-backed server; `unset MLFLOW_TRACKING_URI` or set it to `http://127.0.0.1:5000`.
- **`Connection refused`**: start the MLflow server in Terminal A, confirm `curl -fsS http://127.0.0.1:5000/health`.
- **`ModuleNotFoundError`**: activate `.venv11` and install the lab requirements.
- **`Model logged without a signature`**: ensure `train.py` logs an `input_example` and `signature`.
- **Integer missing-value warning**: see note in Step 4; do not suppress warnings blindly.
- **`Address already in use`**: check `sudo ss -ltnp | grep ':5000'`.
