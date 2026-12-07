# D04 — Open a Historical DVC Dataset Directly in Python

**Learning goal:** Load `dvc-demo-v1` or `dvc-demo-v2` with `dvc.api.open()` without checking out the whole project.

**Prerequisite:** Finish D01 and create real Git tags `dvc-demo-v1` and `dvc-demo-v2`.

**Run all commands from the `3_dvc_lab/` (the DVC repository root)**, the directory containing `dvc.yaml`.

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

## Why this feature matters

This mini-lab focuses on one tool capability. It uses the existing full `preprocess → train → evaluate → predict` project; it does not replace that workflow.

## Steps

1. Choose an existing Git revision.
2. Use `dvc.api.open(path, repo, rev)` to read the correct CSV content.
3. Switch the revision and compare row counts.


## Create `3_dvc_lab/feature_labs/D04_historical_python/code/read_historical_data.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Choose the saved revision, not a made-up DVC version number.
from pathlib import Path
import sys
import dvc.api
import pandas as pd

LAB_ROOT = Path(__file__).resolve().parents[3]
revision = sys.argv[1] if len(sys.argv) > 1 else "dvc-demo-v1"
path = "version_demo/student_data.csv"
```

### Code block 2

```python
# STEP 2 - Load content for that Git revision directly.
with dvc.api.open(path=path, repo=str(LAB_ROOT), rev=revision, mode="r") as stream:
    dataset = pd.read_csv(stream)
print("Revision:", revision)
print("Rows:", len(dataset))
print(dataset.head(3).to_string(index=False))
```

## Run

```bash
python feature_labs/D04_historical_python/code/read_historical_data.py dvc-demo-v1
```

## Observe

Switch to `dvc-demo-v2` and observe 30 instead of 20 rows, without `git checkout`.

## Reflection

How does the Git tag identify the right `.dvc` metadata and stored data content?

**Troubleshooting:** Run from the `3_dvc_lab/` (the DVC repository root); activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.


## Try the second version

```bash
python feature_labs/D04_historical_python/code/read_historical_data.py dvc-demo-v2
```

If the version has been pushed to a remote, DVC can retrieve it when the caller has storage access. A historical Git tag alone is insufficient if the underlying data is unavailable.
