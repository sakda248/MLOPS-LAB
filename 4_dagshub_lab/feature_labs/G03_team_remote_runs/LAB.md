# G03 — Team Runs in One DagsHub Experiment

**Learning goal:** Train a model on each learner’s own machine and send comparable runs, metrics, model artifacts and dataset inputs to a shared server.

**Prerequisite:** Run `python -m src.preprocess` in `4_dagshub_lab` first. Install scikit-learn, pandas and MLflow. Export DagsHub variables and your own token.

## One-copy setup for this DagsHub feature lab

Complete B03 first (`git init`, `dvc init`, initial pipeline, and DagsHub repository permissions). Use the **separate** `4_dagshub_lab/.venv11` environment. Each learner enters their own token; do not store it in source files.

```bash
# STEP 1 — Enter the standalone DagsHub project and activate its environment
cd ~/pias-mlops/4_dagshub_lab
source .venv11/bin/activate

# STEP 2 — Install the lab requirements if needed
python -m pip install -r requirements.txt
python -m pip install -r requirements-mlflow.txt
python -m pip install -r requirements-dvc.txt

# STEP 3 — Configure access to YOUR DagsHub repository
export DAGSHUB_USER="YOUR_USERNAME"
export DAGSHUB_REPO="YOUR_CHURN_REPO"
export MLFLOW_TRACKING_USERNAME="$DAGSHUB_USER"
read -rsp "DagsHub token: " MLFLOW_TRACKING_PASSWORD; echo
export MLFLOW_TRACKING_PASSWORD
export MLFLOW_TRACKING_URI="https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.mlflow"
```

Repeat **Step 3** in a new terminal, because exported credentials belong only to the current shell. Configure the DVC remote separately as shown in the B03 lab or G02; do not reuse `dvc remote add` for an existing named remote.

### DVC remote, only for G02 or remote data access

Run the DVC remote configuration from the main B03 `LAB.md` **once** after confirming DagsHub credentials and permissions. Keep remote credentials in `.dvc/config.local` (not Git). Example DVC remote commands are preserved in `4_dagshub_lab/LAB.md`.

## Step 2 — Create or review the Python file(s)

### `submit_team_run.py`

**Review** `feature_labs/G03_team_remote_runs/code/submit_team_run.py`. Copy the complete block into the file.

```python
import argparse
import hashlib
import os
import subprocess
from pathlib import Path
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, accuracy_score

p = argparse.ArgumentParser()
p.add_argument("--team", required=True)
p.add_argument("--trees", type=int, default=40)
args = p.parse_args()
user = os.environ["DAGSHUB_USER"]
repo = os.environ["DAGSHUB_REPO"]
os.environ.setdefault("MLFLOW_TRACKING_USERNAME", user)
if not os.getenv("MLFLOW_TRACKING_PASSWORD"):
    raise SystemExit("Missing MLFLOW_TRACKING_PASSWORD")
mlflow.set_tracking_uri(f"https://dagshub.com/{user}/{repo}.mlflow")
mlflow.set_experiment("PIAS_Churn_Team_Challenge")
train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")
x_train, y_train = train.drop(columns="outcome"), train["outcome"]
x_test, y_test = test.drop(columns="outcome"), test["outcome"]
model = RandomForestClassifier(n_estimators=args.trees, random_state=42)
model.fit(x_train, y_train)
pred = model.predict(x_test)
test_sha = hashlib.sha256(Path("data/processed/test.csv").read_bytes()).hexdigest()
raw_sha = hashlib.sha256(Path("data/raw/customer_churn.csv").read_bytes()).hexdigest()
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
with mlflow.start_run(run_name=f"{args.team}_trees{args.trees}") as run:
    mlflow.log_param("n_estimators", args.trees)
    mlflow.log_metrics({"f1": f1_score(y_test, pred), "accuracy": accuracy_score(y_test, pred)})
    mlflow.set_tags({"team": args.team, "test_sha256": test_sha, "raw_sha256": raw_sha,
                     "git_commit": commit, "algorithm": "RandomForest"})
    mlflow.log_input(mlflow.data.from_pandas(train, name="churn_train", targets="outcome"), context="training")
    mlflow.log_input(mlflow.data.from_pandas(test, name="churn_test", targets="outcome"), context="testing")
    info = mlflow.sklearn.log_model(sk_model=model, name="model")
    mlflow.set_tag("model_uri", info.model_uri)
    print("Run ID:", run.info.run_id)
    print("Model URI:", info.model_uri)
```

## Step 3 — Run from `4_dagshub_lab`

```bash
python feature_labs/G03_team_remote_runs/code/submit_team_run.py --team team_a --trees 40
python feature_labs/G03_team_remote_runs/code/submit_team_run.py --team team_b --trees 80
```

## Step 4 — Observe and explain

Two runs appear in the shared DagsHub experiment. Compare their parameters, metrics, dataset inputs and logged model artifacts.

**Questions:** What lives in Git, what lives in DVC, and what lives in MLflow? Which action is shared and which stays local? How can another learner check your result?

**Documentation:** https://dagshub.com/docs/feature_guide/experiment_tracking/

**Safety:** Synthetic example only. Never paste or commit personal access tokens. Some commands write remotely; only run them on your own training repository with appropriate permission.
