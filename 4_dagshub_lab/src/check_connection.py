import os
from mlflow.tracking import MlflowClient

uri = os.environ.get("MLFLOW_TRACKING_URI")
if not uri:
    raise SystemExit("Set MLFLOW_TRACKING_URI before running this script.")
client = MlflowClient(tracking_uri=uri)
print("Tracking server:", uri)

for experiment in client.search_experiments():
    print(experiment.experiment_id, experiment.name)
