import argparse
import os
from mlflow.tracking import MlflowClient

p = argparse.ArgumentParser()
p.add_argument("--model-name", default="PIAS_Churn_Team_Registry")
p.add_argument("--version", required=True)
p.add_argument("--approve", action="store_true")
args = p.parse_args()
if not args.approve:
    raise SystemExit("Approval required: add --approve after review")
uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
client = MlflowClient(tracking_uri=uri)
client.get_model_version(args.model_name, args.version)
client.set_registered_model_alias(args.model_name, "champion", args.version)
print("Approved champion:", args.model_name, "version", args.version)
