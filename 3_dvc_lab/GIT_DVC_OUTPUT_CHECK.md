# Git vs DVC: Output Tracking Preflight

## What causes the error?

`dvc repro` may fail with `output ... is already tracked by SCM (e.g. Git)` when a generated output declared in `dvc.yaml` is also in the Git index. This commonly happens after an early `git add .`.

**Fix Git's index, not the file:** `git rm --cached -- PATH`. Do **not** delete your CSV or model with `rm`, and do **not** use `dvc add` on pipeline outputs.

## B02: the workshop-root project

Run from `3_dvc_lab/` (the location of the lab-local `dvc.yaml`):

```bash
python code/check_git_dvc_outputs.py
# Only if tracked outputs are reported:
python code/check_git_dvc_outputs.py --fix
git status --short
dvc repro
```

The source dataset `data/raw/data.csv` uses `dvc add`; outputs in `output/` use `dvc repro`.

## B03: standalone Customer Churn project

Run from `4_dagshub_lab/` with its own `.git` and `dvc.yaml`:

```bash
python src/check_git_dvc_outputs.py
# Only if tracked outputs are reported:
python src/check_git_dvc_outputs.py --fix
git status --short
dvc repro
```

The source dataset `data/raw/customer_churn.csv` uses `dvc add`; the generated train/test CSV and model use `dvc repro`.

## After success

```bash
dvc status
# If a remote is configured:
dvc push
# Check staged changes before committing:
git status --short
# Stage the pointer, DVC metadata and ignore rules as appropriate, then commit.
```

**Read-only preflight is the default.** `--fix` is explicit because changing the Git index should be a conscious action. After cleanup, commit the Git changes so teammates do not encounter the same conflict.
