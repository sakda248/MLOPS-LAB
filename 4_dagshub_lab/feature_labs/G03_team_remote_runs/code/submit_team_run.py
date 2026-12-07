import argparse
import hashlib
import os
import subprocess
from pathlib import Path
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, accuracy_score

p = argparse.ArgumentParser()
p.add_argument("--team", required=True)
p.add_argument("--trees", type=int, default=40)
args = p.parse_args()
user = os.environ["DAGSHUB_USER"]
repo = os.environ["DAGSHUB_REPO"]
os.environ.setdefault("MLFLOW_TRACKING_USERNAME", user)
if not os.getenv("MLFLOW_TRACKING_PASSWORD"):
    raise SystemExit("Missing MLFLOW_TRACKING_PASSWORD")
mlflow.set_tracking_uri(f"https://dagshub.com/{user}/{repo}.mlflow")
mlflow.set_experiment("PIAS_Churn_Team_Challenge")
train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")
x_train, y_train = train.drop(columns="outcome"), train["outcome"]
x_test, y_test = test.drop(columns="outcome"), test["outcome"]
model = RandomForestClassifier(n_estimators=args.trees, random_state=42)
model.fit(x_train, y_train)
pred = model.predict(x_test)
test_sha = hashlib.sha256(Path("data/processed/test.csv").read_bytes()).hexdigest()
raw_sha = hashlib.sha256(Path("data/raw/customer_churn.csv").read_bytes()).hexdigest()
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
with mlflow.start_run(run_name=f"{args.team}_trees{args.trees}") as run:
    mlflow.log_param("n_estimators", args.trees)
    mlflow.log_metrics({"f1": f1_score(y_test, pred), "accuracy": accuracy_score(y_test, pred)})
    mlflow.set_tags({"team": args.team, "test_sha256": test_sha, "raw_sha256": raw_sha,
                     "git_commit": commit, "algorithm": "RandomForest"})
    mlflow.log_input(mlflow.data.from_pandas(train, name="churn_train", targets="outcome"), context="training")
    mlflow.log_input(mlflow.data.from_pandas(test, name="churn_test", targets="outcome"), context="testing")
    info = mlflow.sklearn.log_model(sk_model=model, name="model")
    mlflow.set_tag("model_uri", info.model_uri)
    print("Run ID:", run.info.run_id)
    print("Model URI:", info.model_uri)
