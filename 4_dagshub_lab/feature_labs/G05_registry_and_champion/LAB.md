# G05 — Shared Model Registry & Human Champion Approval

**Learning goal:** Register a selected logged model, assign `candidate`, then explicitly approve `champion` before inference.

**Prerequisite:** Complete G03 and G04. Copy a trustworthy Run ID from the leaderboard. Model Registry write permissions are required.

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

### `register_candidate.py`

**Review** `feature_labs/G05_registry_and_champion/code/register_candidate.py`. Copy the complete block into the file.

```python
import argparse
import os
import mlflow
from mlflow.tracking import MlflowClient

p = argparse.ArgumentParser()
p.add_argument("--run-id", required=True)
p.add_argument("--model-name", default="PIAS_Churn_Team_Registry")
args = p.parse_args()
uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
mlflow.set_tracking_uri(uri)
client = MlflowClient(tracking_uri=uri)
run = client.get_run(args.run_id)
model_uri = run.data.tags.get("model_uri")
if not model_uri:
    raise SystemExit("Run has no logged model URI; complete G03 first")
registered = mlflow.register_model(model_uri=model_uri, name=args.model_name)
client.set_registered_model_alias(args.model_name, "candidate", registered.version)
print("Registered candidate:", args.model_name, "version", registered.version)
```

### `approve_champion.py`

**Review** `feature_labs/G05_registry_and_champion/code/approve_champion.py`. Copy the complete block into the file.

```python
import argparse
import os
from mlflow.tracking import MlflowClient

p = argparse.ArgumentParser()
p.add_argument("--model-name", default="PIAS_Churn_Team_Registry")
p.add_argument("--version", required=True)
p.add_argument("--approve", action="store_true")
args = p.parse_args()
if not args.approve:
    raise SystemExit("Approval required: add --approve after review")
uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
client = MlflowClient(tracking_uri=uri)
client.get_model_version(args.model_name, args.version)
client.set_registered_model_alias(args.model_name, "champion", args.version)
print("Approved champion:", args.model_name, "version", args.version)
```

### `predict_champion.py`

**Review** `feature_labs/G05_registry_and_champion/code/predict_champion.py`. Copy the complete block into the file.

```python
import os
import mlflow
import mlflow.sklearn
import pandas as pd

uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
mlflow.set_tracking_uri(uri)
model = mlflow.sklearn.load_model("models:/PIAS_Churn_Team_Registry@champion")
customer = pd.DataFrame([{"tenure_months": 6, "monthly_spend": 85,
                          "support_tickets": 3, "days_since_login": 12}])
print("Predicted outcome:", int(model.predict(customer)[0]))
```

## Step 3 — Run from `4_dagshub_lab`

```bash
python feature_labs/G05_registry_and_champion/code/register_candidate.py --run-id YOUR_RUN_ID
python feature_labs/G05_registry_and_champion/code/approve_champion.py --version YOUR_VERSION --approve
python feature_labs/G05_registry_and_champion/code/predict_champion.py
```

## Step 4 — Observe and explain

The DagsHub Model Registry contains a version and aliases. Changing `champion` changes what the inference script loads; do not auto-promote the top run.

**Questions:** What lives in Git, what lives in DVC, and what lives in MLflow? Which action is shared and which stays local? How can another learner check your result?

**Documentation:** https://dagshub.com/docs/integration_guide/mlflow_tracking/

**Safety:** Synthetic example only. Never paste or commit personal access tokens. Some commands write remotely; only run them on your own training repository with appropriate permission.
