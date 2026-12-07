# STEP 1 - Connect to the tracking store and locate the experiment.
import os
from pathlib import Path
import mlflow
from mlflow.tracking import MlflowClient

ROOT = Path(__file__).resolve().parents[4]
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
experiment = mlflow.get_experiment_by_name("PIAS_MLflow_Feature_Labs")
if experiment is None:
    raise SystemExit("Run M01 first to create the experiment.")
# STEP 2 - Rank measured runs using MLflowClient.
client = MlflowClient()
runs = client.search_runs([experiment.experiment_id], order_by=["metrics.f1 DESC"], max_results=20)
for run in runs:
    if "f1" in run.data.metrics:
        print(run.info.run_id[:8], "C=", run.data.params.get("C", "-"),
              "F1=", round(run.data.metrics["f1"], 3),
              "Accuracy=", round(run.data.metrics.get("accuracy", 0.0), 3))
