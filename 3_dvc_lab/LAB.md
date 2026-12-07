# B02 — DVC: a complete 3-stage pipeline

**Goal:** Build independent preprocess → train → evaluate scripts, then let DVC decide which stages need to rerun.

## Before you start

All terminal commands are run from **`3_dvc_lab/`**. Work through the steps in order.

## One-copy DVC installation (run from the DVC repository root)

```bash
# STEP 1 — Enter the standalone DVC lab and activate Python 3.11
cd ~/pias-mlops/3_dvc_lab
source ../.venv11/bin/activate
python -m pip install --upgrade pip

# STEP 2 — Install core ML + DVC with S3 support
python -m pip install -r requirements-base.txt
python -m pip install -r requirements-dvc.txt

# STEP 3 — Initialize Git and DVC only if needed
[ -d .git ] || git init -b main
[ -d .dvc ] || dvc init
```

Complete this block **once**. Follow the lab commands below to track source data, check Git/DVC output conflicts, and reproduce the pipeline.

## Hands-on steps

1. Install `dvc[s3]` independently of MLflow: `python -m pip install -r requirements-dvc.txt`.
2. From the `3_dvc_lab` project directory initialize Git and DVC if not already initialized (`git init`, `dvc init`).
3. If Git already tracks the raw CSV, run `git rm --cached data/raw/data.csv` once; then `dvc add data/raw/data.csv`.
4. Write the four scripts shown below into `3_dvc_lab/code/`. The provided lab-local `dvc.yaml` points to these files and `params.yaml` sets the algorithm.
5. Run the **Git/DVC output preflight** below (use `--fix` only if it reports a conflict); then run `dvc repro`, `dvc metrics show`, and `dvc status`. Run `dvc repro` again to observe stage skipping.
6. Change `train.algorithm: logistic` to `forest` in `params.yaml`; rerun and inspect what changed. Try `dvc repro -f` deliberately.
7. Configure a DVC Remote in B03 before running `dvc push`; local DVC tracking works without a remote.

**Cheat sheet:** [`DVC_CHEATSHEET.md`](DVC_CHEATSHEET.md).

### DVC configuration (copy if missing)

**`params.yaml`**

```yaml
train:
  algorithm: logistic
```

**`dvc.yaml`**

```yaml
stages:
  preprocess:
    cmd: python code/preprocess.py
    deps:
      - code/preprocess.py
      - data/raw/data.csv
    outs:
      - output/train.csv
      - output/test.csv
  train:
    cmd: python code/train.py
    deps:
      - code/train.py
      - output/train.csv
    params:
      - train.algorithm
    outs:
      - output/model.joblib
  evaluate:
    cmd: python code/evaluate.py
    deps:
      - code/evaluate.py
      - output/model.joblib
      - output/test.csv
    metrics:
      - output/metrics.json
```

## Build the code, step by step

In the **Guided** edition, start with the empty `code/` folder and copy the blocks into the named files. The instructor solutions contain exact copies. In the **Ready** edition, open the already created files, trace the code, and execute it.

### `3_dvc_lab/code/preprocess.py`

*Purpose:* Read the source dataset, split it reproducibly, and save training and held-out testing files.

Create the file at the exact path above. Copy the blocks **in order** into the same file (include every line). The blocks concatenate to the complete supplied source file.

**STEP 1 - Load data tracked by DVC.**

```python
# STEP 1 - Load data tracked by DVC.
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
data = pd.read_csv(ROOT / "data/raw/data.csv")

```

*What to notice:* Identify the input, transformation, and result in these lines.

**STEP 2 - Create repeatable train and test outputs.**

```python
# STEP 2 - Create repeatable train and test outputs.
train, test = train_test_split(data, test_size=0.25, random_state=42, stratify=data["outcome"])
out = ROOT / "output"
out.mkdir(exist_ok=True)
train.to_csv(out / "train.csv", index=False)
test.to_csv(out / "test.csv", index=False)
print("Preprocess:", len(train), len(test))
```

*What to notice:* Identify the input, transformation, and result in these lines.


### `3_dvc_lab/code/train.py`

*Purpose:* Fit the selected algorithm and save its model artifact; optionally log the training run.

Create the file at the exact path above. Copy the blocks **in order** into the same file (include every line). The blocks concatenate to the complete supplied source file.

**STEP 1 - Read the DVC training output and a YAML parameter.**

```python
# STEP 1 - Read the DVC training output and a YAML parameter.
from pathlib import Path
import pandas as pd
import joblib
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "output"
train = pd.read_csv(out / "train.csv")
algorithm = yaml.safe_load((ROOT / "params.yaml").read_text())["train"]["algorithm"]

```

*What to notice:* Identify the input, transformation, and result in these lines.

**STEP 2 - Train the selected algorithm and save its artifact.**

```python
# STEP 2 - Train the selected algorithm and save its artifact.
if algorithm == "logistic":
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
elif algorithm == "forest":
    model = RandomForestClassifier(n_estimators=50, random_state=42)
else:
    raise ValueError("Select 'logistic' or 'forest' in params.yaml")
model.fit(train.drop(columns="outcome"), train["outcome"])
joblib.dump(model, out / "model.joblib")
print("Trained:", algorithm)
```

*What to notice:* Identify the input, transformation, and result in these lines.


### `3_dvc_lab/code/evaluate.py`

*Purpose:* Compute metrics against test records the model has not trained on.

Create the file at the exact path above. Copy the blocks **in order** into the same file (include every line). The blocks concatenate to the complete supplied source file.

**STEP 1 - Load the saved model and held-out test set.**

```python
# STEP 1 - Load the saved model and held-out test set.
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "output"
test = pd.read_csv(out / "test.csv")
model = joblib.load(out / "model.joblib")  # Trusted workshop file.

```

*What to notice:* Identify the input, transformation, and result in these lines.

**STEP 2 - Save metrics for dvc metrics show/diff.**

```python
# STEP 2 - Save metrics for dvc metrics show/diff.
pred = model.predict(test.drop(columns="outcome"))
scores = {"accuracy": float(accuracy_score(test["outcome"], pred)),
          "f1": float(f1_score(test["outcome"], pred))}
(out / "metrics.json").write_text(json.dumps(scores, indent=2))
print(scores)
```

*What to notice:* Identify the input, transformation, and result in these lines.


### `3_dvc_lab/code/predict.py`

*Purpose:* Load a saved model and predict a new example.

Create the file at the exact path above. Copy the blocks **in order** into the same file (include every line). The blocks concatenate to the complete supplied source file.

**STEP 1 - Load the model created by the DVC training stage.**

```python
# STEP 1 - Load the model created by the DVC training stage.
from pathlib import Path
import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parents[1]
model = joblib.load(ROOT / "output/model.joblib")

```

*What to notice:* Identify the input, transformation, and result in these lines.

**STEP 2 - Predict one student.**

```python
# STEP 2 - Predict one student.
example = pd.DataFrame([{"study_hours_weekly": 12, "attendance_pct": 90,
    "assignments_completed_pct": 85, "practice_quiz_avg": 78}])
print("Predicted outcome:", int(model.predict(example)[0]))
```

*What to notice:* Identify the input, transformation, and result in these lines.


## Preflight — Prevent Git/DVC output conflicts (before `dvc repro`)

**Why:** Git may already track an output such as `train.csv` because somebody used `git add .` before configuring DVC. DVC also declares that output in `dvc.yaml` and refuses the overlap. **This is not an error about overwriting an existing file.**

**Step 1 — Create `3_dvc_lab/code/check_git_dvc_outputs.py`** (Guided: copy the full code; Ready: inspect the existing file):

```python
# Check for Git/DVC conflicts before running `dvc repro`.
# Run from the `3_dvc_lab` project directory (where the root dvc.yaml is located).
import subprocess
import sys
from pathlib import Path

OUTPUTS = [
    'output/train.csv',
    'output/test.csv',
    'output/model.joblib',
    'output/metrics.json',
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
python code/check_git_dvc_outputs.py
```

A successful check prints `OK: Git is not tracking DVC pipeline outputs.` and returns exit code `0`. If conflicts are found it prints the exact tracked paths and exits without changing Git.

**Step 3 — Only when conflicts are reported, review the paths and run:**

```bash
python code/check_git_dvc_outputs.py --fix
```

This runs `git rm --cached -- <tracked output>` for the listed files. `--cached` removes the files **from the Git index, not from your local disk**. Check `git status --short` afterward. The lab-local `.gitignore` rules prevent Git from re-adding them.

**Step 4 — Run the pipeline normally:**

```bash
dvc repro
```

For B02, run all commands from **`3_dvc_lab/`**; the lab `.gitignore` already excludes `3_dvc_lab/output/`. The checker only looks at listed DVC outputs—it does not touch source files.

**Remember:** `dvc add` is for source datasets; generated outputs listed in `dvc.yaml` are managed by `dvc repro`. After the successful run, `git add` and commit `dvc.yaml`, `dvc.lock`, the `.gitignore` and any `.dvc` pointer files. Use `dvc push` to upload the data itself; it does not replace `git push`.


## Run and observe

```bash
# Dependencies and Git/DVC initialization are complete above.
dvc add data/raw/data.csv
python code/check_git_dvc_outputs.py
# If conflicts are found, review the paths and rerun with --fix.
dvc repro
dvc metrics show
dvc status
python code/predict.py
```

## Learning questions

- Why must `dvc add` not target `output/train.csv` from `dvc.yaml`?
- What is the role of `dvc.lock`?
- What happens when only a training parameter changes?

## Common troubleshooting

- Run commands **from the `3_dvc_lab` project directory** (the folder containing all six numbered folders).
- `ModuleNotFoundError`: activate `.venv11` and install the requirements for the specific lab.
- DVC stage `skipping`: no tracked input changed; `dvc repro -f` forces a full run.
- DVC output overlaps with Git: run `python code/check_git_dvc_outputs.py` before `dvc repro`; use `--fix` after reviewing its report. Local files are preserved.
- DagsHub HTTP 403: check the tracking URL, token and repository write permission. Git credentials and MLflow credentials are separate.
- Code-server's Markdown Preview works reliably through HTTPS or `localhost` via an SSH tunnel. Avoid publicly exposed unencrypted HTTP.

## More hands-on practice (v18)

After this full pipeline, see [`FEATURE_LABS.md`](FEATURE_LABS.md) for the additional focused feature labs.
