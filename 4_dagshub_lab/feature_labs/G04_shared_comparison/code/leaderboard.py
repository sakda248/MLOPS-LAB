import hashlib
import os
from pathlib import Path
from mlflow.tracking import MlflowClient

uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
client = MlflowClient(tracking_uri=uri)
exp = client.get_experiment_by_name("PIAS_Churn_Team_Challenge")
if exp is None:
    raise SystemExit("No team experiment yet. Complete G03 first.")
test_sha = hashlib.sha256(Path("data/processed/test.csv").read_bytes()).hexdigest()
raw_sha = hashlib.sha256(Path("data/raw/customer_churn.csv").read_bytes()).hexdigest()
runs = client.search_runs([exp.experiment_id], max_results=200)
valid = [r for r in runs if r.data.tags.get("test_sha256") == test_sha
         and r.data.tags.get("raw_sha256") == raw_sha]
valid.sort(key=lambda r: r.data.metrics.get("f1", -1), reverse=True)
print("Comparable runs:", len(valid), "of", len(runs))
for r in valid:
    print(r.data.tags.get("team"), r.info.run_id, "F1:", r.data.metrics.get("f1"))
