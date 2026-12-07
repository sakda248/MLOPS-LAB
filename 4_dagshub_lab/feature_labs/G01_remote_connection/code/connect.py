import os
import mlflow
from mlflow.tracking import MlflowClient

user = os.environ["DAGSHUB_USER"]
repo = os.environ["DAGSHUB_REPO"]
if not os.getenv("MLFLOW_TRACKING_PASSWORD"):
    raise SystemExit("Set MLFLOW_TRACKING_PASSWORD to your own DagsHub token")
os.environ.setdefault("MLFLOW_TRACKING_USERNAME", user)

uri = f"https://dagshub.com/{user}/{repo}.mlflow"
mlflow.set_tracking_uri(uri)
experiments = MlflowClient().search_experiments()
print("Connected to:", uri)
print("Experiments visible:", len(experiments))
