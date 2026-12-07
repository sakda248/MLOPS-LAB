# D03 — Run Experiments and Compare Metrics without Editing Python

**Goal:** Try two algorithms as DVC experiments while keeping Python training code unchanged.

**Before starting:** Run B02 and make at least one Git commit containing `dvc.yaml`, `params.yaml`, scripts and `dvc.lock`. DVC experiments use a Git baseline.

## One-copy DVC mini-lab setup

Complete B02 first and run from **`3_dvc_lab/`**, the Git/DVC repository containing `dvc.yaml`.

```bash
# STEP 1 — Activate the existing workshop environment
cd ~/pias-mlops/3_dvc_lab
source ../.venv11/bin/activate

# STEP 2 — Install the DVC requirements if needed
python -m pip install -r requirements-base.txt
python -m pip install -r requirements-dvc.txt
```

Keep your Git/DVC history intact. Do not use `dvc add` on pipeline outputs; use `dvc repro`.

## Step 1 — Create two experiments with different parameter overrides

```bash
dvc exp run -S train.algorithm=logistic
dvc exp run -S train.algorithm=forest
```

## Step 2 — Compare tracked experiment parameters and metrics

```bash
dvc exp show
dvc metrics show
dvc exp list
```

## Step 3 — Restore/inspect your normal working pipeline; no automatic promotion

```bash
dvc status
git status --short
```

## What to observe

Two experiment entries should appear, with the same dataset and different training settings. DVC experiments do not create MLflow runs automatically.

## Reflection

How is a DVC experiment different from an MLflow run?

This lab uses the existing B02 `dvc.yaml`, `params.yaml`, and source scripts. No additional Python file is needed.
