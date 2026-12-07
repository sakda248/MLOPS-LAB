# DVC Cheat Sheet — CLI + Python API

**Level:** B02 (basic) → A01 (historic versions) → A04 (shared datasets).  
**Learning idea:** Git records code and DVC pointers; DVC stores/retrieves large datasets and pipeline outputs.

DVC is primarily managed with **terminal CLI commands**. Its Python API is especially useful for **reading a specific dataset version**. This guide covers the practical commands used in PIAS, not every DVC subcommand.

## 0. Install and check

Run from **`3_dvc_lab/`**, the directory with `dvc.yaml`.

```bash
python -m pip install -r requirements-dvc.txt
dvc version
git status
```

If necessary, initialize Git and DVC only once:

```bash
git init                   # Only if this is not already a Git repository
dvc init                   # Only if DVC has not been initialized
```

`dvc[s3]` includes support for S3-compatible storage such as DagsHub's DVC remote. Installing `dvc` alone may not include the S3 remote driver.

## 1. Commands for starting and tracking a dataset

| CLI command | Meaning / when to use |
|---|---|
| `dvc init` | Initialize DVC metadata in a Git project |
| `dvc add data/raw/data.csv` | Track a **source/raw** dataset; creates a `.dvc` pointer |
| `dvc status` | Check whether data/pipeline is out of date |
| `dvc status -c` | Compare local DVC cache against remote storage |
| `dvc list .` | List DVC-tracked project items |
| `dvc diff` | Compare tracked data changes between Git revisions |
| `dvc version` | Display installed DVC version and environment |
| `dvc doctor` | Diagnose DVC-related environment and configuration problems |

**Do not use `dvc add` on any file listed under `outs:` or `metrics:` in a DVC pipeline stage.** For this project, the generated `train.csv`, `test.csv`, `model.joblib`, and `metrics.json` belong to `dvc.yaml`.

If a generated output is already tracked by Git, stop Git tracking **without deleting the actual file**:

```bash
git rm --cached output/train.csv  # Only if Git tracks this file
# Repeat for any other generated output tracked by Git.
```

### Git/DVC output conflict check (new in v20)

Run **before** `dvc repro` from `3_dvc_lab/`:

```bash
python code/check_git_dvc_outputs.py
# Only if the checker reports an overlap:
python code/check_git_dvc_outputs.py --fix
```

`--fix` uses `git rm --cached` only on generated outputs that Git actually tracks; it does not delete local files. See [GIT_DVC_OUTPUT_CHECK.md](GIT_DVC_OUTPUT_CHECK.md).


## 2. Run a reproducible pipeline

| CLI command | Meaning / when to use |
|---|---|
| `dvc dag` | Display pipeline dependency graph |
| `dvc repro` | Run changed/missing stages in dependency order |
| `dvc repro preprocess` | Run the selected stage and its dependencies |
| `dvc repro train` | Run training and its dependencies |
| `dvc repro -s train` | Run just `train` without its dependencies |
| `dvc repro -f` | Force all stages to rerun |
| `dvc repro -f -s train` | Force only training |
| `dvc params show` | Display recorded parameter settings |
| `dvc params diff` | Compare parameter changes across revisions |
| `dvc metrics show` | Display recorded evaluation metrics |
| `dvc metrics diff` | Compare metrics between revisions |
| `dvc exp run` | Run an experiment tracked by DVC experiments |
| `dvc exp show` | Compare DVC experiment results |

```bash
# First run executes preprocess -> train -> evaluate:
dvc repro

# No changes? All stages should be skipped on the second run:
dvc repro

# Force a new run for teaching purposes:
dvc repro -f

# See outputs:
dvc metrics show
```

This lab's project-root files are `dvc.yaml` and `params.yaml`; its stages are `preprocess`, `train`, and `evaluate`.

## 3. Data storage and sharing

| CLI command | Meaning / when to use |
|---|---|
| `dvc remote add -d origin <remote-url>` | Add a default remote storage location |
| `dvc remote list` | List DVC remote names and URLs |
| `dvc remote modify origin endpointurl <url>` | Configure a compatible S3 endpoint |
| `dvc remote modify --local origin access_key_id <value>` | Store a credential locally rather than in Git |
| `dvc push` | Upload DVC-tracked data and model artifacts to the remote |
| `dvc pull` | Download and check out data declared by selected revision |
| `dvc fetch` | Download into local DVC cache without checking out files |
| `dvc checkout` | Restore workspace files from available local DVC cache |
| `dvc get <repo> <path> -o <out>` | Download a versioned file without tracking it in this project |
| `dvc import <repo> <path> -o <out>` | Import and track a dataset dependency from another DVC repository |
| `dvc update <import-file.dvc>` | Update a tracked imported dependency to a newer revision |

Use the DagsHub UI's DVC remote setup instructions for the exact endpoint associated with your repository. Credentials are never placed in `dvc.yaml` or shared ZIPs.

## 4. Create Dataset V1 / V2

Git tags identify snapshots of DVC pointer metadata. The bytes must be uploaded to the DVC remote for collaborators to retrieve them.

```bash
# When the raw CSV is already DVC-tracked:
dvc add data/raw/data.csv
dvc push
git add data/raw/data.csv.dvc .gitignore
git commit -m "Dataset v1"
git tag data-v1

# After editing the raw CSV to create a genuinely new version:
dvc add data/raw/data.csv
dvc push
git add data/raw/data.csv.dvc
git commit -m "Dataset v2"
git tag data-v2

git push origin main --tags
```

If your Git branch is not `main`, use its actual name. Do not create a second tag named `data-v1` without deliberately changing existing history.

**Reproduce an old snapshot in your workspace:**

```bash
git switch --detach data-v1
dvc pull
# Explore; commit/stash local changes before switching revisions.
git switch main
dvc pull
```

**Or read the old dataset directly from Python (no checkout needed):**

```python
import dvc.api
import pandas as pd

revision = "data-v1"  # Existing Git tag/commit; must be available
with dvc.api.open(
    path="data/raw/data.csv",
    repo=".",
    rev=revision,
) as file:
    df = pd.read_csv(file)

print(revision, len(df), "rows")
```

## 5. Python API reference

These calls read DVC-tracked data or metadata without invoking the DVC CLI manually.

| Python call | Why / when |
|---|---|
| `dvc.api.open(path="...", repo=".", rev="data-v1")` | Stream a historical version of a DVC-tracked file |
| `dvc.api.read(path="...", repo=".", rev="data-v1")` | Read a DVC-tracked text file directly into a string |
| `dvc.api.get_url(path="...", repo=".", rev="data-v1")` | Resolve the corresponding remote object URL (not a public link by itself) |
| `dvc.api.params_show(repo=".")` | Load parameters from the current repository |
| `dvc.api.metrics_show(repo=".")` | Load recorded DVC metrics |

```python
import dvc.api

params = dvc.api.params_show(repo=".")
print("Training algorithm:", params.get("train", {}).get("algorithm"))

# After 'dvc repro' has created metrics:
metrics = dvc.api.metrics_show(repo=".")
print(metrics)
```

**Remote repository example:**

```python
import dvc.api
import pandas as pd

repo = "https://dagshub.com/sakda.loet/SakdaRepo.git"
with dvc.api.open(
    path="data/raw/data.csv",
    repo=repo,
    rev="data-v1",
) as file:
    shared_data = pd.read_csv(file)

print(shared_data.shape)
```

The remote example requires Git metadata, a real tag, uploaded DVC data and appropriate repository/DVC remote permissions. It is an example, not proof that your private remote is accessible anonymously.

## 6. DVC and Git: do different jobs

| Need | Tool | Command |
|---|---|---|
| Track Python code | Git | `git add ... && git commit -m ...` |
| Track a raw dataset | DVC | `dvc add ...` |
| Record code + DVC pointer metadata | Git | `git add *.dvc dvc.yaml dvc.lock && git commit -m ...` (adjust paths) |
| Run tracked pipeline | DVC | `dvc repro` |
| Upload dataset content | DVC | `dvc push` |
| Upload Git commits/tags | Git | `git push --tags` |
| Read historical data without checkout | DVC Python API | `dvc.api.open(..., rev="data-v1")` |

**`dvc commit` is not `git commit`.** It has no `-m` argument. Most learners should use `dvc repro` for pipeline outputs, and `dvc add` for raw inputs.

### Common errors

| Message | Likely cause | Fix |
|---|---|---|
| `overlaps with an output of stage preprocess` | Tried `dvc add` on a pipeline output | Run `dvc repro` instead |
| `output ... already tracked by SCM` | Git already tracks the output | `git rm --cached <path>`; then rerun |
| `Stage ... didn't change, skipping` | Inputs/code/parameters unchanged | This is correct; use `dvc repro -f` to demonstrate rerunning |
| `cannot find remote` | No default DVC remote | Configure remote and verify `dvc remote list` |
| `No such rev` | The Git tag/commit does not exist or is not fetched | Fetch tags and inspect `git tag -l` |
| `networkx ... nx-loopback` warning | Dependency warning unrelated to pipeline output conflict | Diagnose separately only if it causes a failure |

## Reference documentation

- [DVC Python API](https://dvc.org/doc/api-reference)
- [DVC `open()`](https://dvc.org/doc/api-reference/open)
- [DVC `repro`](https://dvc.org/doc/command-reference/repro)
- [DVC `push`/`pull`](https://dvc.org/doc/command-reference/pull)
- [DVC data registry](https://dvc.org/doc/example-scenarios/data-registry/tutorial)
