# DVC Lab — standalone project files

This lab now owns its dependencies and tracked data:

- `requirements-base.txt` — model-training packages
- `requirements-dvc.txt` — DVC with S3 support
- `data/raw/data.csv` — source data for `dvc add`
- `dvc.yaml` and `params.yaml` — pipeline definition and configuration
- `code/` — preprocess, train, evaluate, predict and Git/DVC preflight

**Working directory for DVC and Git commands:** `~/pias-mlops/3_dvc_lab`.
The Python script files can also be executed by full path from `3_dvc_lab/`.
Do not run DVC commands from `3_dvc_lab/`; the DVC repository is this lab directory.

```bash
cd ~/pias-mlops/3_dvc_lab
source ../.venv11/bin/activate
python -m pip install -r requirements-base.txt
python -m pip install -r requirements-dvc.txt
[ -d .git ] || git init -b main
[ -d .dvc ] || dvc init
# If raw data is already tracked by Git, first use: git rm --cached data/raw/data.csv
dvc add data/raw/data.csv
python code/check_git_dvc_outputs.py
dvc repro
dvc metrics show
python code/predict.py
```

`dvc push` requires a configured remote. This example does not automatically publish data.
