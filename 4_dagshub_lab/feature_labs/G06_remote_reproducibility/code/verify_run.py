import argparse
import hashlib
import os
import subprocess
from pathlib import Path
from mlflow.tracking import MlflowClient

p = argparse.ArgumentParser()
p.add_argument("--run-id", required=True)
args = p.parse_args()
uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
run = MlflowClient(tracking_uri=uri).get_run(args.run_id)
files = {"raw_sha256": "data/raw/customer_churn.csv", "test_sha256": "data/processed/test.csv"}
for tag, filename in files.items():
    actual = hashlib.sha256(Path(filename).read_bytes()).hexdigest()
    expected = run.data.tags.get(tag)
    print(filename, "MATCH" if actual == expected else "MISMATCH")
    if actual != expected:
        raise SystemExit("Dataset differs from the recorded run")
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
print("Git commit matches:", commit == run.data.tags.get("git_commit"))
