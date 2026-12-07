# G01 — Connect to DagsHub Remote MLflow

**Learning goal:** Distinguish a local MLflow store from a DagsHub-hosted shared tracking server.

**Prerequisite:** Create an **existing** DagsHub repository first; contributors must have write access. Install `requirements-mlflow.txt`. Do not run training yet.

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

### `connect.py`

**Review** `feature_labs/G01_remote_connection/code/connect.py`. Copy the complete block into the file.

```python
import os
import mlflow
from mlflow.tracking import MlflowClient

user = os.environ["DAGSHUB_USER"]
repo = os.environ["DAGSHUB_REPO"]
if not os.getenv("MLFLOW_TRACKING_PASSWORD"):
    raise SystemExit("Set MLFLOW_TRACKING_PASSWORD to your own DagsHub token")
os.environ.setdefault("MLFLOW_TRACKING_USERNAME", user)

uri = f"https://dagshub.com/{user}/{repo}.mlflow"
mlflow.set_tracking_uri(uri)
experiments = MlflowClient().search_experiments()
print("Connected to:", uri)
print("Experiments visible:", len(experiments))
```

### Optional DagsHub Python SDK — `sdk_connect.py`

DagsHub also provides a Python SDK. This optional script uses the official `dagshub.init()` shortcut to set up MLflow tracking for an **existing** repository; it may request authentication interactively. Install it separately to avoid adding SDK dependencies to every other lab:

```bash
python -m pip install dagshub
```

Copy this complete source into `feature_labs/G01_remote_connection/code/sdk_connect.py` (Guided) or review the file (Ready):

```python
import os
import dagshub
import mlflow

# The repository must already exist on DagsHub.
dagshub.init(repo_owner=os.environ["DAGSHUB_USER"],
             repo_name=os.environ["DAGSHUB_REPO"], mlflow=True, dvc=False)
print("Tracking URI:", mlflow.get_tracking_uri())
```

Run with:

```bash
python feature_labs/G01_remote_connection/code/sdk_connect.py
```

See https://dagshub.com/docs/client/reference/setup for the DagsHub SDK API. Do not give student accounts repository creation privileges unless intended.

## Step 3 — Run from `4_dagshub_lab`

```bash
python feature_labs/G01_remote_connection/code/connect.py
```

## Step 4 — Observe and explain

The remote URI and number of visible experiments. A 401/403 means credentials or permissions need attention.

**Questions:** What lives in Git, what lives in DVC, and what lives in MLflow? Which action is shared and which stays local? How can another learner check your result?

**Documentation:** https://dagshub.com/docs/integration_guide/mlflow_tracking/

**Safety:** Synthetic example only. Never paste or commit personal access tokens. Some commands write remotely; only run them on your own training repository with appropriate permission.
