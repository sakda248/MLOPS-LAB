# This lab starts fresh

This B03 lab uses `4_dagshub_lab/` as its independent Git/DVC root and a **different dataset** (`data/raw/customer_churn.csv`). Run CLI commands from that folder. See `LAB.md` for the exact procedure.

# DagsHub Integration Cheat Sheet — Python + Git + DVC + MLflow

**Level:** B03 (integration) → A02 (multi-model registry) → A04 (team collaboration).  
**Learning idea:** DagsHub hosts the shared Git repository, DVC remote storage and MLflow tracking/registry interfaces; it does **not** replace Git, DVC or MLflow APIs.

This is a practical workshop reference. Commands that contact DagsHub need an account, permissions, and network access.

## 1. Know the three URLs

| Purpose | Example | Used by |
|---|---|---|
| Git repository | `https://dagshub.com/sakda.loet/SakdaRepo.git` | `git clone`, `git push` |
| MLflow tracking | `https://dagshub.com/sakda.loet/SakdaRepo.mlflow` | `mlflow.set_tracking_uri` |
| DVC S3-compatible endpoint | `https://dagshub.com/sakda.loet/SakdaRepo.s3` | DVC remote `endpointurl` |

Replace owner/repository values when students work in a different project. A Git remote does not automatically configure a DVC remote or MLflow authentication.

## 2. Authenticate safely — one token per student

**Do not paste a token into shared `*.py`, `LAB.md`, `dvc.yaml`, or Git URLs.** Use a token stored in your own environment or a secure prompt.

```python
import os
import getpass

os.environ["MLFLOW_TRACKING_USERNAME"] = input("DagsHub username: ").strip()
os.environ["MLFLOW_TRACKING_PASSWORD"] = getpass.getpass("DagsHub token: ")
os.environ["MLFLOW_TRACKING_URI"] = (
    "https://dagshub.com/sakda.loet/SakdaRepo.mlflow"
)
```

Environment variables above apply to the **current Python process** and processes launched from it. They do not persist automatically between terminal sessions or configure Git credentials.

For automated scripts, obtain credentials from a securely set environment variable instead of prompting. Never commit the credential value.

## 3. Python integration: direct MLflow configuration

| Python command | What it is for |
|---|---|
| `os.environ["MLFLOW_TRACKING_USERNAME"] = username` | Choose DagsHub user for MLflow auth |
| `os.environ["MLFLOW_TRACKING_PASSWORD"] = token` | Supply access token to the MLflow HTTP client |
| `mlflow.set_tracking_uri(uri)` | Tell MLflow to log to this DagsHub repository |
| `mlflow.get_tracking_uri()` | Verify the actual target |
| `mlflow.set_experiment("PIAS_Team_Lab")` | Put every team in the same experiment |
| `MlflowClient(tracking_uri=uri).search_experiments()` | Verify that authentication permits read access |
| `mlflow.start_run(run_name="team01_forest")` | Create a team-specific run |
| `mlflow.set_tag("student_id", "team01")` | Make runs identifiable in the leaderboard |
| `mlflow.log_param("dvc_revision", "data-v1")` | Tie a run to a specific DVC data version |
| `mlflow.log_input(dataset, context="training")` | Show actual dataset metadata under the run |
| `mlflow.sklearn.log_model(model, name="model")` | Save a fitted model to the shared server |

```python
import os
import mlflow
from mlflow.tracking import MlflowClient

uri = "https://dagshub.com/sakda.loet/SakdaRepo.mlflow"
if not os.getenv("MLFLOW_TRACKING_USERNAME") or not os.getenv("MLFLOW_TRACKING_PASSWORD"):
    raise SystemExit("Set your own DagsHub MLflow username and token first")

mlflow.set_tracking_uri(uri)
client = MlflowClient(tracking_uri=uri)
print([(e.experiment_id, e.name) for e in client.search_experiments()])
```

Use the complete lab file `4_dagshub_lab/LAB.md` for the first integration exercise.

## 4. Alternative: official DagsHub Python client

```bash
python -m pip install dagshub
```

| Python command | What it is for |
|---|---|
| `import dagshub` | Import the optional DagsHub SDK |
| `dagshub.init(repo_owner="sakda.loet", repo_name="SakdaRepo", mlflow=True)` | Initialize MLflow tracking integration for a DagsHub repository |
| `dagshub.auth.get_token(fail_if_no_token=True)` | Retrieve an already cached token without opening an OAuth browser; fails if none exists |
| `dagshub.auth.get_authenticator()` | Obtain a DagsHub HTTP authenticator for custom HTTP clients |
| `dagshub.auth.add_app_token(token)` | Save a token in the DagsHub client cache; do not hardcode token strings |

Use either **direct MLflow configuration** (section 3) or **`dagshub.init`** to configure MLflow. Avoid configuring both in ways that override one another. `dagshub.init` can also initialize a repository and optionally configure a DVC remote; for workshops, manual DVC setup makes the separate responsibilities easier to understand.

## 5. Git commands — share code, not data bytes

```bash
# Once per machine:
git clone https://dagshub.com/sakda.loet/SakdaRepo.git

# Inside that repository:
git remote -v
git status
git add 2_mlflow_lab/ 3_dvc_lab/ 4_dagshub_lab/ dvc.yaml params.yaml
git commit -m "Add PIAS workshop exercises"
git push
```

If students repeatedly get a username/password prompt, a **temporary** Git credential helper is preferable to storing a token in plaintext:

```bash
git config --global credential.helper 'cache --timeout=3600'
# First push: enter your own username + access token as the password.
```

This Git setting does **not** authenticate MLflow or DVC storage.

## 6. DVC commands — share tracked dataset bytes

In the workshop root **after `dvc init`**, configure the remote using the values from your DagsHub repo's **DVC Remote** page:

```bash
# Only if no DVC remote named origin exists:
dvc remote add -d origin s3://dvc

dvc remote modify origin endpointurl \
  https://dagshub.com/sakda.loet/SakdaRepo.s3

dvc remote list
```

For DagsHub's S3-compatible endpoint, configure storage credentials **locally**. Follow the repo's current DVC Remote instructions for the credential fields and token format; avoid putting secrets in version-controlled `.dvc/config`:

```bash
# Illustrative; substitute your OWN token locally, not in shared materials:
# dvc remote modify --local origin access_key_id <YOUR_DAGSHUB_TOKEN>
# dvc remote modify --local origin secret_access_key <YOUR_DAGSHUB_TOKEN>

dvc push  # Upload DVC-tracked data to configured remote
dvc pull  # Retrieve tracked data for selected Git/DVC revision
```

`dvc push` uploads data and DVC pipeline outputs; **`git push` uploads the metadata** that tells collaborators which data version they need.

## 7. Team competition: connect data, experiments, models

The instructor makes a Git-tagged DVC dataset `data-v1` available and gives students access to the repository and storage. Each learner should:

1. Retrieve the same `data-v1` dataset through `dvc pull` or `dvc.api.open(..., rev="data-v1")`.
2. Use the same test split and metric definitions as other learners.
3. Log the **real** dataset revision, `f1`, `accuracy`, model name and team ID to a shared MLflow experiment.
4. Log the dataset with `mlflow.log_input()` to make run lineage visible.
5. Let the instructor inspect comparable runs and approve any Registry promotion.

```python
import mlflow

mlflow.set_tracking_uri("https://dagshub.com/sakda.loet/SakdaRepo.mlflow")
mlflow.set_experiment("PIAS_Team_Competition")

# Requires valid credentials and results from a real training process.
with mlflow.start_run(run_name="team01_forest"):
    mlflow.set_tag("team", "team01")
    mlflow.log_param("dataset_revision", "data-v1")
    # mlflow.log_metric("f1", your_calculated_f1)
    # mlflow.sklearn.log_model(your_trained_model, name="model")
```

The comments above are intentional placeholders for actual measured results; do not publish fabricated metrics as if measured.

## 8. Instructor Model Registry commands

```python
import mlflow
from mlflow.tracking import MlflowClient

# Requires the DagsHub MLflow tracking URI and the instructor's credentials.
client = MlflowClient()
versions = client.search_model_versions("name='PIAS_Logistic'")
for version in versions:
    print(version.name, version.version, version.run_id)

# Promote only after checking F1/accuracy, data version and approvals:
# client.set_registered_model_alias("PIAS_Logistic", "champion", "2")

# After promotion, load with:
# model = mlflow.pyfunc.load_model("models:/PIAS_Logistic@champion")
```

The Model Registry, MLflow experiment tracking and Git repository are distinct features even when DagsHub displays them together.

## 9. Diagnose failures

| Symptom | What it usually means | What to check |
|---|---|---|
| `git push` asks for a password | Git HTTPS credentials not cached | Username, token, Git credential helper |
| `MLflow 403 /runs/update` | Reopening an existing run may be disallowed, or token lacks permission | Use `MlflowClient.log_metric(run_id, ...)` for completed runs; verify permissions |
| `MLflow 403 /runs/log-metric` | Not authorized to log data | Tracking URI, user token, collaborator permissions |
| `dvc push` returns 403 | DVC storage auth/permissions are wrong | Remote endpoint and `.dvc/config.local` values |
| DagsHub **Datasets** tab is empty | Dataset not logged to source run, or UI view differs | `mlflow.log_input` then check the source run |
| Student can see but not submit | Read-only access | Instructor must grant appropriate Write permissions |
| A student's result is not comparable | Different raw data or split | DVC revision, file hash and held-out test set |

### Official documentation

- [DagsHub MLflow integration](https://dagshub.com/docs/integration_guide/mlflow_tracking/)
- [DagsHub Python client setup (`dagshub.init`)](https://dagshub.com/docs/client/reference/setup/)
- [DagsHub Python client authentication](https://dagshub.com/docs/client/reference/auth/)
- [DVC Remote](https://dvc.org/doc/command-reference/remote/add)

## Git/DVC output-tracking preflight (v20)

Inside `4_dagshub_lab/` (the standalone DagsHub Git repo):

```bash
python src/check_git_dvc_outputs.py
# Run only if it prints conflicts:
python src/check_git_dvc_outputs.py --fix
dvc repro
```

Git should track source code, `.dvc` pointers and DVC metadata—not generated train/test files or cached model outputs. `--fix` stops Git tracking while retaining the files on disk. Full explanation: [GIT_DVC_OUTPUT_CHECK.md](GIT_DVC_OUTPUT_CHECK.md).
