# G04 — Compare Remote Runs Fairly

**Learning goal:** Read shared runs through MLflowClient and rank only runs evaluated on the identical test CSV.

**Prerequisite:** Complete G03, or have two team members submit runs to the same experiment with their own accounts.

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

### `leaderboard.py`

**Review** `feature_labs/G04_shared_comparison/code/leaderboard.py`. Copy the complete block into the file.

```python
import hashlib
import os
from pathlib import Path
from mlflow.tracking import MlflowClient

uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
client = MlflowClient(tracking_uri=uri)
exp = client.get_experiment_by_name("PIAS_Churn_Team_Challenge")
if exp is None:
    raise SystemExit("No team experiment yet. Complete G03 first.")
test_sha = hashlib.sha256(Path("data/processed/test.csv").read_bytes()).hexdigest()
raw_sha = hashlib.sha256(Path("data/raw/customer_churn.csv").read_bytes()).hexdigest()
runs = client.search_runs([exp.experiment_id], max_results=200)
valid = [r for r in runs if r.data.tags.get("test_sha256") == test_sha
         and r.data.tags.get("raw_sha256") == raw_sha]
valid.sort(key=lambda r: r.data.metrics.get("f1", -1), reverse=True)
print("Comparable runs:", len(valid), "of", len(runs))
for r in valid:
    print(r.data.tags.get("team"), r.info.run_id, "F1:", r.data.metrics.get("f1"))
```

## Step 3 — Run from `4_dagshub_lab`

```bash
python feature_labs/G04_shared_comparison/code/leaderboard.py
```

## Step 4 — Observe and explain

Runs from other test sets are excluded. The highest F1 is a **candidate**, not an automatically approved champion.

**Questions:** What lives in Git, what lives in DVC, and what lives in MLflow? Which action is shared and which stays local? How can another learner check your result?

**Documentation:** https://dagshub.com/docs/feature_guide/experiment_tracking/

**Safety:** Synthetic example only. Never paste or commit personal access tokens. Some commands write remotely; only run them on your own training repository with appropriate permission.
