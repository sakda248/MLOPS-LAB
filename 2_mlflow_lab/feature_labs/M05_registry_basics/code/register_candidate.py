# STEP 1 - Connect to a model-registry-capable tracking server.
import os
from pathlib import Path
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

ROOT = Path(__file__).resolve().parents[4]
uri = os.getenv("MLFLOW_TRACKING_URI", "")
if not uri or uri.startswith("file:"):
    raise SystemExit("Set MLFLOW_TRACKING_URI to an MLflow server with a database store or DagsHub.")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Registry_Intro")
folder = ROOT / "2_mlflow_lab/output"
model = joblib.load(folder / "logistic.joblib")  # Trusted course artifact only.
sample = pd.read_csv(folder / "test.csv").drop(columns="outcome").head(2).astype("float64")
# STEP 2 - Register a new version; promote it to candidate, not champion.
model_name = "PIAS_Student_Candidate_Demo"
with mlflow.start_run(run_name="candidate_registration"):
    logged = mlflow.sklearn.log_model(sk_model=model, name="candidate_model", input_example=sample)
    version = mlflow.register_model(model_uri=logged.model_uri, name=model_name)
client = MlflowClient()
client.set_registered_model_alias(name=model_name, alias="candidate", version=version.version)
print("Registered version:", version.version)
print("Candidate URI:", f"models:/{model_name}@candidate")
print("Use the A03 lab for champion approval.")
