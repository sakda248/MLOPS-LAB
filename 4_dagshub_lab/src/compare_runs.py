import os
from mlflow.tracking import MlflowClient

uri = os.environ["MLFLOW_TRACKING_URI"]
client = MlflowClient(tracking_uri=uri)
experiment = client.get_experiment_by_name("PIAS_Customer_Churn_DagsHub")
if not experiment:
    raise SystemExit("No runs yet: train a model first.")

runs = client.search_runs([experiment.experiment_id], max_results=20)
for run in runs:
    print(run.info.run_id[:8], run.data.params, run.data.metrics)
