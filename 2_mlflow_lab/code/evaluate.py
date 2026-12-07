# STEP 1 - Load two saved models and a held-out test dataset.
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from mlflow.tracking import MlflowClient

ROOT = Path(__file__).resolve().parents[2]
out = ROOT / "2_mlflow_lab/output"
test = pd.read_csv(out / "test.csv")
features = test.columns.drop("outcome")
test[features] = test[features].astype("float64")
runs = json.loads((out / "runs.json").read_text())
client = MlflowClient(tracking_uri=runs["tracking_uri"])
results = {}

# STEP 2 - Log accuracy and F1 to the existing MLflow runs.
for name in ("logistic", "forest"):
    model = joblib.load(out / f"{name}.joblib")  # Only load trusted lab models.
    pred = model.predict(test[features])
    scores = {"accuracy": accuracy_score(test["outcome"], pred),
              "f1": f1_score(test["outcome"], pred)}
    for metric, value in scores.items():
        client.log_metric(runs[name], metric, float(value))
    results[name] = {k: round(float(v), 3) for k, v in scores.items()}
(out / "metrics.json").write_text(json.dumps(results, indent=2))
print(results)
