# B03 — DagsHub Integrated Lab: Customer Churn Classification

**Language:** English. **Use case:** Synthetic customer churn (`outcome`: `1` = churn, `0` = stay).  
**Start fresh:** This module is its **own Git + DVC project**. It does **not** reuse the student dataset in previous labs.

## Learning objectives

1. Start a new Git repository and initialize DVC.
2. Explore a new classification problem with four features and a binary target.
3. Write `preprocess.py`, `train.py`, `evaluate.py`, `predict.py` in separate files.
4. Run all three DVC stages with `dvc repro` and observe `dvc.lock`.
5. Upload raw data, train/test outputs, model, and metrics with `dvc push`.
6. Connect the *same* project to DagsHub's MLflow tracking and model registry.
7. Compare multiple runs and verify dataset inputs and model versions.

**Input columns**

| Column | Meaning |
|---|---|
| `tenure_months` | Length of customer relationship |
| `monthly_spend` | Monthly spending amount |
| `support_tickets` | Support requests |
| `days_since_login` | Days since last login |
| `outcome` | Target: 1 = churn; 0 = stays |

**Data is synthetic for education.** Models should not be used for real customer decisions.

## Required preparation

B03 is **not** the same local MLflow server as B01. It uses a new DagsHub repository and DVC remote. Do not start a second MLflow process. The hosted server is already running at DagsHub. Perform S00 first to install Python 3.11, Git and code-server.

Copy the **Step 3** environment-variable commands into the terminal in which you run `src/train.py` or `dvc repro`; exported variables do not automatically transfer to newly opened terminals.

## Step 0 — Check and start code-server after EC2 startup

Complete S00 once before using this step. After starting or rebooting your EC2 instance, wait for the instance to be running and connect via SSH as `ec2-user`. Run the following on the **EC2 SSH terminal**, not on your laptop. The original S00 installer uses the systemd service `pias-code-server`.

### 0.1 — Check the code-server password

```bash
# Show the saved password (private terminal only)
grep '^password:' ~/.config/code-server/config.yaml
```

Use the value after `password:` to sign in to code-server. Do not share the password, paste it into Git, or display it during screen sharing. If the configuration is missing, complete S00 first; do not rerun the installer just to retrieve the existing password.

### 0.2 — Start code-server if it is not running

```bash
# Check service status
sudo systemctl status pias-code-server --no-pager

# Enable automatic startup on OS boot and start now if needed
sudo systemctl enable --now pias-code-server

# Verify service and listening port
systemctl is-enabled pias-code-server
systemctl is-active pias-code-server
sudo ss -ltnp | grep ':8080'
```

Expected: `enabled`, `active`, and a listener on port 8080 (normally `127.0.0.1:8080` in S00). If already running, `enable --now` does not restart it.

If startup fails, inspect the service logs:

```bash
sudo journalctl -u pias-code-server -n 50 --no-pager
```

If the service is not found, complete the original S00 setup. Do not start a second code-server process on the same port.

### 0.3 — Open code-server from your laptop

Run on your **laptop**, using the current EC2 public IP and your SSH key (the public IP may change after an EC2 stop/start):

```bash
ssh -i aws-key.pem -L 8080:127.0.0.1:8080 ec2-user@YOUR_EC2_PUBLIC_IP
```

Keep the SSH tunnel open. Browse to `http://localhost:8080` and enter the password from Step 0.1. Do not expose port 8080 directly to the public Internet. If the instructor provides an approved HTTPS URL instead, use that URL.

### 0.4 — Open this folder as a separate project

From the workshop root:

```bash
cd 4_dagshub_lab
pwd
```

The `dvc.yaml`, `params.yaml`, `src/`, and `data/` used in this lab are all **inside** `4_dagshub_lab`. If the workshop root is already a Git/DVC project, initialize a **separate nested Git repository** here and run DVC commands from this folder.

## Step 1 — One-copy DagsHub lab installation

Use Python 3.11 on Amazon Linux 2023:

```bash
# STEP 1 — Create and activate this lab's own Python 3.11 environment
[ -d .venv11 ] || python3.11 -m venv .venv11
source .venv11/bin/activate
python -m pip install --upgrade pip

# STEP 2 — Install only B03 requirements (separate groups)
python -m pip install -r requirements.txt
python -m pip install -r requirements-mlflow.txt
python -m pip install -r requirements-dvc.txt

# STEP 3 — Check the environment
python --version
```

`requirements-dvc.txt` contains **only** `dvc[s3]`; it does not depend on MLflow. A package install may take time; if pip backtracks, install from the three files separately as shown.

## Step 2 — Initialize Git and DVC from scratch

Create an **empty repository** on DagsHub first, for example `YOUR_USERNAME/PIAS-Churn-Lab`. Do not overwrite your existing `SakdaRepo` repository. Then:

```bash
git init -b main
git config user.name "YOUR_NAME"
git config user.email "YOUR_EMAIL"
dvc init
```

Track the raw dataset **before** committing it to Git:

```bash
dvc add data/raw/customer_churn.csv
```

`dvc add` creates `data/raw/customer_churn.csv.dvc` and an ignore rule; the CSV bytes go into DVC cache while Git will store the pointer file.

## Step 3 — Configure DagsHub Git, DVC remote and MLflow

```bash
export DAGSHUB_USER="YOUR_USERNAME"
export DAGSHUB_REPO="YOUR_EXACT_REPOSITORY_NAME"
export MLFLOW_TRACKING_URI="https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.mlflow"
export MLFLOW_TRACKING_USERNAME="$DAGSHUB_USER"
read -rsp "DagsHub access token: " DAGSHUB_TOKEN; echo
export MLFLOW_TRACKING_PASSWORD="$DAGSHUB_TOKEN"
```

Each student should use **their own** token with the appropriate write permissions. Never commit tokens or paste them into `.py` source files.

Configure the DVC S3-compatible remote using the repository's **Remote → Data → DVC** instructions:

```bash
dvc remote add -d -f storage s3://dvc
dvc remote modify storage endpointurl "https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.s3"
dvc remote modify --local storage access_key_id "$DAGSHUB_TOKEN"
dvc remote modify --local storage secret_access_key "$DAGSHUB_TOKEN"
```

`--local` writes credentials to `.dvc/config.local`, which must stay out of Git. The DagsHub Storage S3-compatible remote is different from your AWS account's S3 bucket.

Connect the Git remote (the DagsHub repository must already exist):

```bash
git remote set-url origin "https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.git" 2>/dev/null \
  || git remote add origin "https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.git"
```

Git HTTPS push may separately request username and token; Git credentials are not automatically shared with MLflow.

## Step 4 — Create the code files

In the **Guided** edition, create the files in `src/` and copy the Python blocks from the sections below, in order. In the **Ready** edition, inspect and run the completed `.py` files. Both editions contain the same complete code.

### Step 4.1 — `src/preprocess.py`

**Purpose:** Input CSV → train/test CSV. Stratified splitting preserves the outcome ratio and keeps a test set separate from training.

**Code block 1: Load the raw churn dataset and parameters**

```python
from pathlib import Path
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

DATA = Path("data/raw/customer_churn.csv")
params = yaml.safe_load(Path("params.yaml").read_text())["preprocess"]
df = pd.read_csv(DATA)
```

**Code block 2: Split into reproducible train and test datasets**

```python
train, test = train_test_split(
    df, test_size=params["test_size"],
    random_state=params["random_state"], stratify=df["outcome"]
)
Path("data/processed").mkdir(parents=True, exist_ok=True)
train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)
print(f"Train: {len(train)} rows | Test: {len(test)} rows")
```

When finished, save the blocks together in **`src/preprocess.py`**, in the same order. The full source file is exactly the concatenation of these blocks.

### Step 4.2 — `src/train.py`

**Purpose:** Prepared training data → model.joblib + MLflow run. MLflow records model parameters, train/test dataset inputs, and a model artifact; registration is optional.

**Code block 1: Import tools, read parameters and prepared data**

```python
import json
import os
from pathlib import Path
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier

params = yaml.safe_load(Path("params.yaml").read_text())["train"]
train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")
X, y = train.drop(columns="outcome"), train["outcome"]
uri = os.environ.get("MLFLOW_TRACKING_URI")
if not uri:
    raise SystemExit("Set MLFLOW_TRACKING_URI for your DagsHub repository before training.")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_Customer_Churn_DagsHub")
```

**Code block 2: Train a small model and log data, parameters and model to MLflow**

```python
with mlflow.start_run(run_name=f"forest_{params['n_estimators']}") as run:
    model = RandomForestClassifier(**params)
    model.fit(X, y)
    mlflow.log_params(params)
    mlflow.log_input(mlflow.data.from_pandas(
        train, name="churn_training", targets="outcome",
        source="data/processed/train.csv"), context="training")
    mlflow.log_input(mlflow.data.from_pandas(
        test, name="churn_testing", targets="outcome",
        source="data/processed/test.csv"), context="testing")
    registry = "PIAS_CustomerChurnClassifier" if os.getenv("REGISTER_MODEL") == "1" else None
    # Only trust the specific tree type in this locally trained model.
    from inspect import signature
    model_log_options = {}
    if "skops_trusted_types" in signature(mlflow.sklearn.log_model).parameters:
        model_log_options["skops_trusted_types"] = ["sklearn.tree._tree.Tree"]
    mlflow.sklearn.log_model(
        sk_model=model, name="model", input_example=X.head(2),
        registered_model_name=registry, **model_log_options)
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/churn_model.joblib")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/run.json").write_text(json.dumps({
        "run_id": run.info.run_id, "tracking_uri": uri,
        "model_name": registry}, indent=2))
    print("Run ID:", run.info.run_id)
```

When finished, save the blocks together in **`src/train.py`**, in the same order. The full source file is exactly the concatenation of these blocks.

### Step 4.3 — `src/evaluate.py`

**Purpose:** Saved model + held-out data → metrics.json. Logs metrics to the finished run through MlflowClient, avoiding the DagsHub run-reopening 403 issue.

**Code block 1: Load the held-out test set and saved model**

```python
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from mlflow.tracking import MlflowClient

test = pd.read_csv("data/processed/test.csv")
model = joblib.load("models/churn_model.joblib")  # Only load trusted files.
predictions = model.predict(test.drop(columns="outcome"))
metrics = {
    "accuracy": float(accuracy_score(test["outcome"], predictions)),
    "f1": float(f1_score(test["outcome"], predictions, zero_division=0)),
}
```

**Code block 2: Save metrics and log them to the *existing* MLflow run**

```python
Path("reports").mkdir(exist_ok=True)
Path("reports/metrics.json").write_text(json.dumps(metrics, indent=2))
run_info = json.loads(Path("reports/run.json").read_text())
client = MlflowClient(tracking_uri=run_info["tracking_uri"])
for name, score in metrics.items():
    client.log_metric(run_info["run_id"], name, score)
print("Metrics:", metrics)
print("Confusion matrix:\n", confusion_matrix(test["outcome"], predictions))
```

When finished, save the blocks together in **`src/evaluate.py`**, in the same order. The full source file is exactly the concatenation of these blocks.

### Step 4.4 — `src/predict.py`

**Purpose:** New customer → churn prediction. Demonstrates both a local model and, optionally, a versioned registered model.

**Code block 1: Load the selected model (local by default, registry optionally)**

```python
import argparse
import os
import joblib
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--registry", action="store_true", help="Use registered model version")
parser.add_argument("--version", default="1", help="DagsHub Model Registry version")
args = parser.parse_args()

if args.registry:
    import mlflow
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    model = mlflow.sklearn.load_model(f"models:/PIAS_CustomerChurnClassifier/{args.version}")
else:
    model = joblib.load("models/churn_model.joblib")  # Only trusted workshop model.
```

**Code block 2: Predict customer churn using the same four input features**

```python
customer = pd.DataFrame([{
    "tenure_months": 5,
    "monthly_spend": 89.0,
    "support_tickets": 4,
    "days_since_login": 35,
}])
result = int(model.predict(customer)[0])
print("Predicted outcome:", result, "(1 = churn, 0 = stay)")
```

When finished, save the blocks together in **`src/predict.py`**, in the same order. The full source file is exactly the concatenation of these blocks.

### Step 4.5 — `src/check_connection.py`

**Purpose:** MLflow credentials → list of experiments. Validates that your token has access to the DagsHub MLflow server.

**Code block 1: Connect to the shared DagsHub MLflow server**

```python
import os
from mlflow.tracking import MlflowClient

uri = os.environ.get("MLFLOW_TRACKING_URI")
if not uri:
    raise SystemExit("Set MLFLOW_TRACKING_URI before running this script.")
client = MlflowClient(tracking_uri=uri)
print("Tracking server:", uri)
```

**Code block 2: List experiments visible to your account**

```python
for experiment in client.search_experiments():
    print(experiment.experiment_id, experiment.name)
```

When finished, save the blocks together in **`src/check_connection.py`**, in the same order. The full source file is exactly the concatenation of these blocks.

### Step 4.6 — `src/compare_runs.py`

**Purpose:** MLflow experiment → model comparison. Shows experiment parameters and metrics side-by-side without loading every model.

**Code block 1: Find runs from the shared experiment**

```python
import os
from mlflow.tracking import MlflowClient

uri = os.environ["MLFLOW_TRACKING_URI"]
client = MlflowClient(tracking_uri=uri)
experiment = client.get_experiment_by_name("PIAS_Customer_Churn_DagsHub")
if not experiment:
    raise SystemExit("No runs yet: train a model first.")
```

**Code block 2: Show metrics and parameters for recent runs**

```python
runs = client.search_runs([experiment.experiment_id], max_results=20)
for run in runs:
    print(run.info.run_id[:8], run.data.params, run.data.metrics)
```

When finished, save the blocks together in **`src/compare_runs.py`**, in the same order. The full source file is exactly the concatenation of these blocks.

## Step 5 — Check your DagsHub MLflow connection

```bash
python src/check_connection.py
```

A successful result prints an experiment ID and name (or nothing if the repository has no experiments). Permission errors mean your token or repository permissions need attention.

## Preflight — Prevent Git/DVC output conflicts (before `dvc repro`)

**Why:** Git may already track an output such as `train.csv` because somebody used `git add .` before configuring DVC. DVC also declares that output in `dvc.yaml` and refuses the overlap. **This is not an error about overwriting an existing file.**

**Step 1 — Create `src/check_git_dvc_outputs.py`** (Guided: copy the full code; Ready: inspect the existing file):

```python
# Check for Git/DVC conflicts before running `dvc repro`.
# Run from the 4_dagshub_lab/ directory (its own Git/DVC repository root).
import subprocess
import sys
from pathlib import Path

OUTPUTS = [
    'data/processed/train.csv',
    'data/processed/test.csv',
    'models/churn_model.joblib',
    'reports/run.json',
    'reports/metrics.json',
]

if not Path("dvc.yaml").is_file() or not Path(".git").exists():
    raise SystemExit("Open the Git/DVC project root and run git init + dvc init first.")

result = subprocess.run(
    ["git", "ls-files", "--", *OUTPUTS],
    capture_output=True, text=True, check=True,
)
tracked = result.stdout.splitlines()

if not tracked:
    print("OK: Git is not tracking DVC pipeline outputs.")
else:
    print("Git-tracked DVC outputs:")
    for path in tracked:
        print(" -", path)
    if "--fix" not in sys.argv:
        raise SystemExit("Review the paths, then rerun this command with --fix.")
    subprocess.run(["git", "rm", "--cached", "--", *tracked], check=True)
    print("Fixed: Git stopped tracking these files; local files were preserved.")
    print("Ensure these paths are in .gitignore; commit the change later.")
```

**Step 2 — Check without changing anything** from the correct project root:

```bash
python src/check_git_dvc_outputs.py
```

A successful check prints `OK: Git is not tracking DVC pipeline outputs.` and returns exit code `0`. If conflicts are found it prints the exact tracked paths and exits without changing Git.

**Step 3 — Only when conflicts are reported, review the paths and run:**

```bash
python src/check_git_dvc_outputs.py --fix
```

This runs `git rm --cached -- <tracked output>` for the listed files. `--cached` removes the files **from the Git index, not from your local disk**. Check `git status --short` afterward. The existing `.gitignore` rules prevent Git from re-adding them.

**Step 4 — Run the pipeline normally:**

```bash
dvc repro
```

For B03, run inside **`4_dagshub_lab/`**, its separate Git repository. Its `.gitignore` excludes the listed generated outputs. Never run this checker from the workshop root.

**Remember:** `dvc add` is for source datasets; generated outputs listed in `dvc.yaml` are managed by `dvc repro`. After the successful run, `git add` and commit `dvc.yaml`, `dvc.lock`, the `.gitignore` and any `.dvc` pointer files. Use `dvc push` to upload the data itself; it does not replace `git push`.


## Step 6 — Run the entire DVC pipeline

Start with remote model registration **disabled** to understand baseline tracking:

```bash
python src/check_git_dvc_outputs.py
# If conflicts are reported: python src/check_git_dvc_outputs.py --fix
dvc repro
dvc dag
dvc status
```

You should see `preprocess → train → evaluate`, plus a reproducible `dvc.lock`. Observe the generated `data/processed/`, `models/`, and `reports/` files.

Try again:

```bash
dvc repro
```

DVC skips unchanged stages; that is expected. To generate a new MLflow run deliberately:

```bash
dvc repro -f
```

**Important:** DVC pipeline outputs must not also be Git-tracked. Do **not** run `dvc add` on `data/processed/train.csv`, `data/processed/test.csv`, or `models/churn_model.joblib`; those are already managed as `dvc.yaml` outputs.

## Step 7 — Review MLflow and local inference

```bash
python src/predict.py
python src/compare_runs.py
cat reports/metrics.json
```

Open `https://dagshub.com/YOUR_USERNAME/PIAS-Churn-Lab.mlflow`. Inspect the run's parameters, metrics, **Datasets**, and model artifact. Training and testing datasets are recorded with `mlflow.log_input()`.

## Step 8 — Register a model version (optional B03 extension)

Use this only after basic experiment tracking works. Registration is covered more deeply in Advanced A02/A03.

```bash
REGISTER_MODEL=1 dvc repro -f
```

Open the DagsHub **Model Registry**; model name: `PIAS_CustomerChurnClassifier`. Copy the actual version number, then run:

```bash
python src/predict.py --registry --version 1
```

Replace `1` with the version you actually see. Registering a version does **not** automatically assign the `champion` alias or deploy a service.

## Step 9 — Push tracked data and Git metadata

First upload the dataset and pipeline outputs:

```bash
dvc push
```

Then commit Git-managed source and DVC pointer/lock files:

```bash
git add .
git status --short
git commit -m "Add customer churn DVC and MLflow pipeline"
git push -u origin main
```

Git stores Python code, `dvc.yaml`, `dvc.lock`, and DVC pointer files; DVC stores dataset/model bytes. Do not commit `mlruns/`, `.venv/`, or authentication files.

### Optional — Push without repeated username/token prompts (EC2 / code-server)

If `git push` hangs or opens a hidden authentication prompt, press `Ctrl+C`. Use this alternative to the normal Git push commands in Steps 9 and 10. It reuses the username and access token already configured in Step 3; it does not bypass DagsHub authentication or repository permissions.

```bash
# Run in the same terminal as Step 3.
# If needed, restore credentials without displaying the token.
export MLFLOW_TRACKING_USERNAME="$DAGSHUB_USER"
if [ -z "${MLFLOW_TRACKING_PASSWORD:-}" ]; then
  read -rsp "DagsHub access token: " MLFLOW_TRACKING_PASSWORD; echo
fi
export MLFLOW_TRACKING_PASSWORD

# Use an in-memory credential helper for this command only.
GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= SSH_ASKPASS= \
  git -c core.askPass= -c credential.helper= \
  -c 'credential.helper=!f() { if [ "$1" = get ]; then printf "username=%s\npassword=%s\n" "$MLFLOW_TRACKING_USERNAME" "$MLFLOW_TRACKING_PASSWORD"; fi; }; f' \
  push -u origin main
```

First verify that `git remote get-url origin` points to your intended DagsHub repository over HTTPS and that the username/token variables are set. Never use this helper with an untrusted remote. For Step 10, reuse the same command (or omit `-u` after upstream tracking is established). No token is placed in the remote URL, written to Git configuration, or saved by the helper. If authentication fails, check the repository name and token permissions, or rerun Step 3. The token remains in the shell environment until unset or the shell exits.

## Step 10 — Change the data or model, then observe versioning

Change `train.n_estimators` in `params.yaml` from `50` to `100` and run:

```bash
dvc repro
dvc push
git add params.yaml dvc.lock
git commit -m "Try 100 trees"
git push
python src/compare_runs.py
```

This should rerun training and evaluation but not preprocessing. You now have two runs in one MLflow experiment; compare their actual metrics.

For a real data revision, update `data/raw/customer_churn.csv`, run `dvc add data/raw/customer_churn.csv` again, and commit the changed `.dvc` pointer. Always keep evaluation on a held-out test set.

## Quick troubleshooting

| Symptom | Why | Fix |
|---|---|---|
| `git: command not found` | Git not installed | `sudo dnf install -y git` on Amazon Linux 2023 |
| `dvc repro` skips stages | Nothing changed | Expected; use `dvc repro -f` to force a new run |
| `dvc add ...train.csv` overlap | File already a pipeline output | Use `dvc repro`, not `dvc add` |
| `output already tracked by Git` | Git/DVC overlap | Run `python src/check_git_dvc_outputs.py`, review paths, then `--fix` and rerun |
| DagsHub returns 401/403 | Token/permissions or run update | Verify collaborator permissions; `evaluate.py` uses `MlflowClient.log_metric()` |
| `pip install` takes long | Dependency backtracking | Install base, MLflow, and DVC requirements separately |
| Registered Model Datasets blank | Missing dataset inputs or UI limitation | Check Source Run → Datasets; the script logs both inputs |

## Appendix — Troubleshooting from the actual workshop run

Run commands from `4_dagshub_lab/` with `.venv11` activated. Fix the failing layer only; do not reinstall everything or delete the repository.

### T01 — MLflow HTTP 404 (experiments/search or get-by-name)

A wrong repository name (in the instructor run, `MyReo` instead of `MyRepo`) caused both APIs to return 404. A private repository without permission may also return 404. Copy the exact repository name and owner from DagsHub and rerun Step 3. Check token permissions if the name is correct.

```bash
echo "$MLFLOW_TRACKING_URI"
curl -sS --connect-timeout 10 --max-time 30 \
  -u "$MLFLOW_TRACKING_USERNAME:$MLFLOW_TRACKING_PASSWORD" \
  -H 'Content-Type: application/json' \
  -d '{"max_results":10}' \
  "$MLFLOW_TRACKING_URI/api/2.0/mlflow/experiments/search" \
  -w '\nHTTP Status: %{http_code}\n'
python src/check_connection.py
```

Expected: HTTP 200 and no Python exception. 401/403 suggests authentication or permission problems; 404 suggests repository, access or endpoint problems. Do not share credentials or verbose HTTP traces.

### T02 — Random Forest skops serialization fails

Error: `UntrustedTypesFoundException: ['sklearn.tree._tree.Tree']` during `mlflow.sklearn.log_model()`. The updated `src/train.py` and Step 4.2 explicitly allow this one type when the installed MLflow API supports it. This is appropriate only for the model trained locally by this lab; never blindly trust types from external model files. Older MLflow releases without that argument retain their existing serialization behavior.

```bash
grep -A 10 'model_log_options =' src/train.py
python -c 'import mlflow; print(mlflow.__version__)'
dvc repro
dvc metrics show
```

Expected: training and evaluation finish, with `models/churn_model.joblib` and `reports/metrics.json` created. A previous failed run may remain visible in MLflow.

### T03 — MLflow dataset-source and integer-schema warnings

`LocalArtifactDatasetSource` ambiguity and `Inferred schema contains integer column(s)` are warnings, not the cause of the observed failed run. The lab uses local CSV inputs and complete numeric records. In production, explicitly define the data source and missing-value policy, use realistic signature samples, and ensure inference input matches the model schema. Do not suppress all warnings.

### T04 — DVC push: ListObjectsV2 HTTP 404

DVC has a separate S3-compatible endpoint. Correcting the MLflow URI does not correct DVC. Inspect the remote name and endpoint, then rerun Step 3 with the exact repository and correct token.

```bash
dvc remote list
dvc config core.remote
dvc config remote.storage.endpointurl
# After correcting Step 3:
dvc push -r storage
dvc status -c -r storage
```

Expected endpoint: `https://dagshub.com/OWNER/REPOSITORY.s3`; remote URL: `s3://dvc`. The same DagsHub token is used for both S3 credential fields, stored only with `--local`. No retraining is needed. If using another remote name, substitute it for `storage`.

### T05 — Git push: repository not found

The instructor's local commit succeeded but Git still pointed at the misspelled repository. Rerun Step 3 or correct only Git:

```bash
git remote set-url origin "https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.git"
git remote -v
git push -u origin main
```

Expected: push succeeds; no need to commit again. If the remote already contains an initial commit, inspect its history and merge deliberately (`git pull --no-rebase --allow-unrelated-histories origin main` for independently initialized histories); resolve conflicts before pushing. Do not force-push.

### T06 — Git push hangs in EC2 / code-server

Press Ctrl+C. Git may be waiting for a hidden credential prompt. Use the optional non-interactive command in Step 9, or restore interactive terminal authentication:

```bash
unset GIT_ASKPASS SSH_ASKPASS VSCODE_GIT_ASKPASS_NODE VSCODE_GIT_ASKPASS_MAIN VSCODE_GIT_IPC_HANDLE
export GIT_TERMINAL_PROMPT=1
git -c credential.helper= -c core.askPass= push -u origin main
```

Enter your DagsHub username and token when prompted. If it still hangs, check network connectivity:

```bash
curl -I --connect-timeout 10 --max-time 20 https://dagshub.com
git -c credential.helper= -c core.askPass= ls-remote origin
```

Expected: HTTPS responds and Git lists refs (an empty repository may have no refs). The optional Step 9 helper bypasses prompts, not authentication.

### T07 — Git tracks DVC-generated outputs

```bash
python src/check_git_dvc_outputs.py
# Review the reported paths before applying the fix.
python src/check_git_dvc_outputs.py --fix
dvc repro
```

Expected: no Git-tracked DVC outputs. Do not manually `dvc add` files generated by pipeline stages.

### T08 — DVC skips unchanged stages or dvc dag shows (END)

Skipping is normal when dependencies, parameters and outputs are unchanged. Change `params.yaml` for the next experiment. Use `dvc repro -f` only when intentionally forcing execution. At `(END)`, press `q` to exit the pager; alternatively:

```bash
PAGER=cat dvc dag
dvc status
```

### Final verification

```bash
python src/check_connection.py
dvc metrics show
dvc status
dvc push -r storage
dvc status -c -r storage
git status
```

Inspect the staged files before committing, particularly notes and configuration files. Never commit `.dvc/config.local`, access tokens or passwords. If a token was committed, revoke and replace it. After a successful Git push, confirm source files in DagsHub, DVC objects in remote storage and completed runs in MLflow. The instructor observed accuracy 0.6556 and F1 0.4918 for one run; these are examples, not required scores.

## Reflection questions

1. What does `dvc.lock` add that `dvc.yaml` alone cannot provide?
2. Why does `dvc push` not replace `git push`?
3. What is the difference between saving `churn_model.joblib` and logging a model to MLflow?
4. Why do we evaluate the model on `test.csv` rather than on training records?
5. Which DagsHub feature answers "what dataset and code produced this model"?

**References:** https://dagshub.com/docs/integration_guide/dvc/ · https://dagshub.com/docs/integration_guide/mlflow_tracking/ · https://mlflow.org/docs/latest/ml/
