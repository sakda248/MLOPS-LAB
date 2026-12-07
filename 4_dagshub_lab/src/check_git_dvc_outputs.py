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
