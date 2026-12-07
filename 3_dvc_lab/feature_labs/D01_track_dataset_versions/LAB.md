# D01 — Track Raw Data and Create Two Versions

**Learning goal:** Observe how DVC tracks changes to a CSV and stores content hashes while Git tracks the .dvc pointer.

**Prerequisite:** Initialize Git and DVC once at the `3_dvc_lab/` (the DVC repository root) (`git init` and `dvc init`). Configure a Git identity if needed.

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

1. Create an independent teaching CSV (`v1`) to avoid changing the main pipeline input.
2. Track it with `dvc add` and commit the pointer to Git as `dvc-demo-v1`.
3. Create `v2`, update the pointer, and tag `dvc-demo-v2`.


## Create `3_dvc_lab/feature_labs/D01_track_dataset_versions/code/make_versioned_data.py`

**Ready-to-Run edition:** the `.py` file exists. Read each block, then run the matching script. The blocks below reconstruct the entire file exactly.

### Code block 1

```python
# STEP 1 - Pick a version and build a small, deterministic dataset.
from pathlib import Path
import sys
import pandas as pd

LAB_ROOT = Path(__file__).resolve().parents[3]
version = sys.argv[1] if len(sys.argv) > 1 else "v1"
if version not in {"v1", "v2"}:
    raise SystemExit("Choose v1 or v2")
data = pd.read_csv(LAB_ROOT / "data/raw/data.csv")
```

### Code block 2

```python
# STEP 2 - Save a different number of records for each version.
count = 20 if version == "v1" else 30
out = LAB_ROOT / "version_demo/student_data.csv"
out.parent.mkdir(exist_ok=True)
data.head(count).to_csv(out, index=False)
print(version, "rows:", count, "saved:", out)
```

## Run

```bash
python feature_labs/D01_track_dataset_versions/code/make_versioned_data.py v1
```

## Observe

Compare `student_data.csv.dvc` after v1 and v2: the content hash and size should change.

## Reflection

Why does Git store the small `.dvc` pointer rather than the large data contents?

**Troubleshooting:** Run from the `3_dvc_lab/` (the DVC repository root); activate the virtual environment. Avoid committing generated model files or access tokens. For remote tracking, use your own authorized credentials.


## Step 3 — Track V1 and save its identity

Run from the `3_dvc_lab/` (the DVC repository root). Use a clean Git worktree before tagging.

```bash
python feature_labs/D01_track_dataset_versions/code/make_versioned_data.py v1
dvc add version_demo/student_data.csv
git add version_demo/student_data.csv.dvc version_demo/.gitignore
git commit -m "DVC version-demo dataset V1"
git tag dvc-demo-v1
```

## Step 4 — Update to V2, then save the new pointer

```bash
python feature_labs/D01_track_dataset_versions/code/make_versioned_data.py v2
dvc add version_demo/student_data.csv
git add version_demo/student_data.csv.dvc
git commit -m "DVC version-demo dataset V2"
git tag dvc-demo-v2
```

## Step 5 — Optional remote sharing (after B03 remote setup)

```bash
dvc remote list
dvc push
git push origin main --tags
```

DVC needs both the **data in a DVC remote** and the **Git-tracked metadata/tags** for another collaborator to retrieve historical versions. Do not run `dvc add` on the pipeline outputs in `3_dvc_lab/output/`; those belong to DVC stages.
