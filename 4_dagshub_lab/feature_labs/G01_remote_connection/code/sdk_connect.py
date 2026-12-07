import os
import dagshub
import mlflow

# The repository must already exist on DagsHub.
dagshub.init(repo_owner=os.environ["DAGSHUB_USER"],
             repo_name=os.environ["DAGSHUB_REPO"], mlflow=True, dvc=False)
print("Tracking URI:", mlflow.get_tracking_uri())
