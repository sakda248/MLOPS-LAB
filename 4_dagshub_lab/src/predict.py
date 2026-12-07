import argparse
import os
import joblib
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--registry", action="store_true", help="Use registered model version")
parser.add_argument("--version", default="1", help="DagsHub Model Registry version")
args = parser.parse_args()

if args.registry:
    import mlflow
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    model = mlflow.sklearn.load_model(f"models:/PIAS_CustomerChurnClassifier/{args.version}")
else:
    model = joblib.load("models/churn_model.joblib")  # Only trusted workshop model.

customer = pd.DataFrame([{
    "tenure_months": 5,
    "monthly_spend": 89.0,
    "support_tickets": 4,
    "days_since_login": 35,
}])
result = int(model.predict(customer)[0])
print("Predicted outcome:", result, "(1 = churn, 0 = stay)")
