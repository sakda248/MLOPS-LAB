# G06 — Reproduce and Verify Another Team’s Run

**Learning goal:** Verify raw data, held-out test data, and Git commit used by a remote experiment, then rerun the pipeline.

**Prerequisite:** Complete G03 with Git committed and DVC data pushed. On another EC2/Colab clone the same repository, checkout the run’s Git revision and `dvc pull`.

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

### `verify_run.py`

**Review** `feature_labs/G06_remote_reproducibility/code/verify_run.py`. Copy the complete block into the file.

```python
import argparse
import hashlib
import os
import subprocess
from pathlib import Path
from mlflow.tracking import MlflowClient

p = argparse.ArgumentParser()
p.add_argument("--run-id", required=True)
args = p.parse_args()
uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
run = MlflowClient(tracking_uri=uri).get_run(args.run_id)
files = {"raw_sha256": "data/raw/customer_churn.csv", "test_sha256": "data/processed/test.csv"}
for tag, filename in files.items():
    actual = hashlib.sha256(Path(filename).read_bytes()).hexdigest()
    expected = run.data.tags.get(tag)
    print(filename, "MATCH" if actual == expected else "MISMATCH")
    if actual != expected:
        raise SystemExit("Dataset differs from the recorded run")
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
print("Git commit matches:", commit == run.data.tags.get("git_commit"))
```

## Step 3 — Run from `4_dagshub_lab`

```bash
python feature_labs/G06_remote_reproducibility/code/verify_run.py --run-id YOUR_RUN_ID
dvc repro
```

## Step 4 — Observe and explain

Dataset hashes match and the Git commit identifies the code revision. A Git mismatch warns you to switch to the recorded revision before claiming full reproduction.

**Questions:** What lives in Git, what lives in DVC, and what lives in MLflow? Which action is shared and which stays local? How can another learner check your result?

**Documentation:** https://dagshub.com/docs/use_cases/reproduce_experiment_results/

**Safety:** Synthetic example only. Never paste or commit personal access tokens. Some commands write remotely; only run them on your own training repository with appropriate permission.
