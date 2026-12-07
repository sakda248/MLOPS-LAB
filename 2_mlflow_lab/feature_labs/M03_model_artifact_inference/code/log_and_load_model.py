# STEP 1 - Read the existing model and two example records.
from pathlib import Path
import os
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn

ROOT = Path(__file__).resolve().parents[4]
folder = ROOT / "2_mlflow_lab/output"
model = joblib.load(folder / "logistic.joblib")  # Trusted course artifact only.
examples = pd.read_csv(folder / "test.csv").drop(columns="outcome").head(2)
# STEP 2 - Save the model in MLflow and immediately load it back.
uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("PIAS_MLflow_Feature_Labs")
with mlflow.start_run(run_name="model_save_and_load"):
    info = mlflow.sklearn.log_model(sk_model=model, name="student_classifier", input_example=examples)
    restored_model = mlflow.sklearn.load_model(info.model_uri)
    print("Model URI:", info.model_uri)
    print("Predictions:", restored_model.predict(examples).tolist())
