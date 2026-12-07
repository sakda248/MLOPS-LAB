# DagsHub Feature Labs — G01–G06

All documentation is in English. The existing customer churn end-to-end lab remains unchanged. These six mini-labs deepen the DagsHub-specific features rather than repeating generic MLflow or DVC basics.

- [G01 — Connect to DagsHub Remote MLflow](feature_labs/G01_remote_connection/LAB.md)
- [G02 — DagsHub DVC Remote & File Browser](feature_labs/G02_remote_dvc_storage/LAB.md)
- [G03 — Team Runs in One DagsHub Experiment](feature_labs/G03_team_remote_runs/LAB.md)
- [G04 — Compare Remote Runs Fairly](feature_labs/G04_shared_comparison/LAB.md)
- [G05 — Shared Model Registry & Human Champion Approval](feature_labs/G05_registry_and_champion/LAB.md)
- [G06 — Reproduce and Verify Another Team’s Run](feature_labs/G06_remote_reproducibility/LAB.md)

## One-time setup for all G01–G06 mini-labs

Run from **`4_dagshub_lab`** (not the workshop root). Create a DagsHub repository and grant each learner their own contributor permissions. Use the existing B03 clean-start `LAB.md` for `git init`, `dvc init`, data tracking and first pipeline run.

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-mlflow.txt
python -m pip install -r requirements-dvc.txt
export DAGSHUB_USER="YOUR_USERNAME"
export DAGSHUB_REPO="YOUR_CHURN_REPO"
export MLFLOW_TRACKING_USERNAME="$DAGSHUB_USER"
read -rsp "DagsHub token: " MLFLOW_TRACKING_PASSWORD; echo
export MLFLOW_TRACKING_PASSWORD
```

Never commit credentials. The MLflow token and Git HTTPS credentials are **separate**; contributors need write access for remote logging. For G02, follow **DagsHub → Remote → Data → DVC** and store DVC token values only in `.dvc/config.local` using `dvc remote modify --local`.

```bash
# Example only: replace the user/repository with your own.
dvc remote add -d storage s3://dvc
dvc remote modify storage endpointurl "https://dagshub.com/${DAGSHUB_USER}/${DAGSHUB_REPO}.s3"
dvc remote modify --local storage access_key_id "$MLFLOW_TRACKING_PASSWORD"
dvc remote modify --local storage secret_access_key "$MLFLOW_TRACKING_PASSWORD"
```

If you already have a `storage` remote, inspect it with `dvc remote list`; **do not re-add** it. Existing DVC files must be committed to Git, and the data must be uploaded via `dvc push` to be visible to collaborators.

**Optional DagsHub SDK:** G01 includes an additional Python example using `dagshub.init()`; install `dagshub` only for that optional extension.
