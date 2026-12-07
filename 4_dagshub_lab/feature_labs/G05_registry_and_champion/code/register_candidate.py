import argparse
import os
import mlflow
from mlflow.tracking import MlflowClient

p = argparse.ArgumentParser()
p.add_argument("--run-id", required=True)
p.add_argument("--model-name", default="PIAS_Churn_Team_Registry")
args = p.parse_args()
uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
mlflow.set_tracking_uri(uri)
client = MlflowClient(tracking_uri=uri)
run = client.get_run(args.run_id)
model_uri = run.data.tags.get("model_uri")
if not model_uri:
    raise SystemExit("Run has no logged model URI; complete G03 first")
registered = mlflow.register_model(model_uri=model_uri, name=args.model_name)
client.set_registered_model_alias(args.model_name, "candidate", registered.version)
print("Registered candidate:", args.model_name, "version", registered.version)
