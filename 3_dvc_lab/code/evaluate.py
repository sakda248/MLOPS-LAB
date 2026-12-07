# STEP 1 - Load the saved model and held-out test set.
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "output"
test = pd.read_csv(out / "test.csv")
model = joblib.load(out / "model.joblib")  # Trusted workshop file.

# STEP 2 - Save metrics for dvc metrics show/diff.
pred = model.predict(test.drop(columns="outcome"))
scores = {"accuracy": float(accuracy_score(test["outcome"], pred)),
          "f1": float(f1_score(test["outcome"], pred))}
(out / "metrics.json").write_text(json.dumps(scores, indent=2))
print(scores)
