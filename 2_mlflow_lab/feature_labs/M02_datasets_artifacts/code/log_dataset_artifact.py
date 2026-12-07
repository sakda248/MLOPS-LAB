# STEP 1 - Prepare two datasets and a short report.
from pathlib import Path
import os
import pandas as pd
import mlflow

ROOT = Path(__file__).resolve().parents[4]
output = ROOT / "2_mlflow_lab/output"
train_path = output / "train.csv"
test_path = output / "test.csv"
train = pd.read_csv(train_path)
test = pd.read_csv(test_path)
report = output / "dataset_report.txt"
report.write_text(f"Training rows: {len(train)}\nTest rows: {len(test)}\n")
# STEP 2 - Record dataset lineage and the report artifact.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Feature_Labs")
with mlflow.start_run(run_name="datasets_and_report"):
    train_input = mlflow.data.from_pandas(train, source=str(train_path), name="student_train", targets="outcome")
    test_input = mlflow.data.from_pandas(test, source=str(test_path), name="student_test", targets="outcome")
    mlflow.log_input(train_input, context="training")
    mlflow.log_input(test_input, context="testing")
    mlflow.log_artifact(str(report), artifact_path="reports")
    mlflow.log_metric("train_rows", len(train))
print("Dataset inputs and report logged.")
