import json
import os
from pathlib import Path
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier

params = yaml.safe_load(Path("params.yaml").read_text())["train"]
train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")
X, y = train.drop(columns="outcome"), train["outcome"]
uri = os.environ.get("MLFLOW_TRACKING_URI")
if not uri:
    raise SystemExit("Set MLFLOW_TRACKING_URI for your DagsHub repository before training.")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_Customer_Churn_DagsHub")

with mlflow.start_run(run_name=f"forest_{params['n_estimators']}") as run:
    model = RandomForestClassifier(**params)
    model.fit(X, y)
    mlflow.log_params(params)
    mlflow.log_input(mlflow.data.from_pandas(
        train, name="churn_training", targets="outcome",
        source="data/processed/train.csv"), context="training")
    mlflow.log_input(mlflow.data.from_pandas(
        test, name="churn_testing", targets="outcome",
        source="data/processed/test.csv"), context="testing")
    registry = "PIAS_CustomerChurnClassifier" if os.getenv("REGISTER_MODEL") == "1" else None
    # Only trust the specific tree type in this locally trained model.
    from inspect import signature
    model_log_options = {}
    if "skops_trusted_types" in signature(mlflow.sklearn.log_model).parameters:
        model_log_options["skops_trusted_types"] = ["sklearn.tree._tree.Tree"]
    mlflow.sklearn.log_model(
        sk_model=model, name="model", input_example=X.head(2),
        registered_model_name=registry, **model_log_options)
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/churn_model.joblib")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/run.json").write_text(json.dumps({
        "run_id": run.info.run_id, "tracking_uri": uri,
        "model_name": registry}, indent=2))
    print("Run ID:", run.info.run_id)
