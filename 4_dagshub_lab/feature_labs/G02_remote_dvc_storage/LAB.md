# G02 — DagsHub DVC Remote & File Browser

**Learning goal:** Push DVC-tracked data to shared remote storage and understand the difference between data objects and Git pointers.

**Prerequisite:** Complete the main B03 `LAB.md`: initialize Git + DVC, run `dvc add data/raw/customer_churn.csv`, and create the pipeline with `dvc repro` in this **same** `4_dagshub_lab` repository. Use the DagsHub **Remote → Data → DVC** instructions.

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

### `check_remote.py`

**Review** `feature_labs/G02_remote_dvc_storage/code/check_remote.py`. Copy the complete block into the file.

```python
from pathlib import Path
import subprocess

subprocess.run(["dvc", "remote", "list"], check=True)
pointer = Path("data/raw/customer_churn.csv.dvc")
print("DVC pointer exists:", pointer.exists())
print("Pipeline definition exists:", Path("dvc.yaml").exists())
print("Lock file exists:", Path("dvc.lock").exists())
print("Credentials stay local:", Path(".dvc/config.local").exists())
```

## Step 3 — Run from `4_dagshub_lab`

```bash
python feature_labs/G02_remote_dvc_storage/code/check_remote.py
python src/check_git_dvc_outputs.py  # Preflight; if conflict, review then rerun with --fix
dvc repro
dvc push
git add .dvc/config data/raw/customer_churn.csv.dvc dvc.yaml dvc.lock
git status --short
# Commit when Git shows staged changes:
git commit -m "Track churn data with DVC"
git push
```

## Step 4 — Observe and explain

On DagsHub, open the repository Files tab and inspect the DVC-tracked dataset. A colored filter/tab is not the proof of success; the `.dvc` pointer and accessible data are.

**Questions:** What lives in Git, what lives in DVC, and what lives in MLflow? Which action is shared and which stays local? How can another learner check your result?

**Documentation:** https://dagshub.com/docs/integration_guide/dvc/

**Safety:** Synthetic example only. Never paste or commit personal access tokens. Some commands write remotely; only run them on your own training repository with appropriate permission.
