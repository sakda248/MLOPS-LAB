import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from mlflow.tracking import MlflowClient

test = pd.read_csv("data/processed/test.csv")
model = joblib.load("models/churn_model.joblib")  # Only load trusted files.
predictions = model.predict(test.drop(columns="outcome"))
metrics = {
    "accuracy": float(accuracy_score(test["outcome"], predictions)),
    "f1": float(f1_score(test["outcome"], predictions, zero_division=0)),
}

Path("reports").mkdir(exist_ok=True)
Path("reports/metrics.json").write_text(json.dumps(metrics, indent=2))
run_info = json.loads(Path("reports/run.json").read_text())
client = MlflowClient(tracking_uri=run_info["tracking_uri"])
for name, score in metrics.items():
    client.log_metric(run_info["run_id"], name, score)
print("Metrics:", metrics)
print("Confusion matrix:\n", confusion_matrix(test["outcome"], predictions))
