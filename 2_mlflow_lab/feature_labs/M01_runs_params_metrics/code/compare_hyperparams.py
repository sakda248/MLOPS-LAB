# STEP 1 - Read the same data for every experiment.
import pandas as pd
import mlflow
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, f1_score
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[4]
folder = ROOT / "2_mlflow_lab/output"
train = pd.read_csv(folder / "train.csv")
test = pd.read_csv(folder / "test.csv")
X_train, y_train = train.drop(columns="outcome"), train["outcome"]
X_test, y_test = test.drop(columns="outcome"), test["outcome"]
# STEP 2 - Log one MLflow run for each hyperparameter value.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Feature_Labs")

for c in (0.1, 1.0, 10.0):
    model = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=1000))
    model.fit(X_train, y_train)
    prediction = model.predict(X_test)
    with mlflow.start_run(run_name=f"logistic_C_{c}"):
        mlflow.log_param("algorithm", "LogisticRegression")
        mlflow.log_param("C", c)
        mlflow.log_metric("accuracy", accuracy_score(y_test, prediction))
        mlflow.log_metric("f1", f1_score(y_test, prediction))
        mlflow.set_tag("lesson", "M01")
    print("Completed run for C =", c)
