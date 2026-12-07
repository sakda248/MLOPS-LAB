# STEP 1 - Load training data and define two models.
from pathlib import Path
import json
import os
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn
from mlflow.models import infer_signature
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
out = ROOT / "2_mlflow_lab/output"

train = pd.read_csv(out / "train.csv")
test = pd.read_csv(out / "test.csv")

features = train.columns.drop("outcome")

train[features] = train[features].astype("float64")
test[features] = test[features].astype("float64")

X, y = train[features], train["outcome"]

models = {
    "logistic": make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000)
    ),
    "forest": RandomForestClassifier(
        n_estimators=50,
        random_state=42
    ),
}

# STEP 2 - Configure MLflow tracking.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")

mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Basic")

runs = {"tracking_uri": uri}

# STEP 3 - Train and track each model.
for name, model in models.items():
    with mlflow.start_run(run_name=name) as run:

        model.fit(X, y)

        mlflow.log_param("algorithm", name)

        mlflow.log_input(
            mlflow.data.from_pandas(
                train, name="train", targets="outcome"
            ),
            context="training"
        )

        mlflow.log_input(
            mlflow.data.from_pandas(
                test, name="test", targets="outcome"
            ),
            context="testing"
        )

        example = X.head(3)
        signature = infer_signature(
            example, model.predict(example)
        )

        # Trust the internal Tree type for locally trained Random Forest.
        trusted_types = (
            ["sklearn.tree._tree.Tree"]
            if name == "forest"
            else []
        )

        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            input_example=example,
            signature=signature,
            skops_trusted_types=trusted_types
        )

        joblib.dump(model, out / f"{name}.joblib")

        runs[name] = run.info.run_id

        print(name, "run:", run.info.run_id)

# STEP 4 - Save run IDs for evaluation.
(out / "runs.json").write_text(
    json.dumps(runs, indent=2)
)

print("Training completed successfully.")