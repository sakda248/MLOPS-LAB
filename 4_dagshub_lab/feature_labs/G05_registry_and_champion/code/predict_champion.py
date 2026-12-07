import os
import mlflow
import mlflow.sklearn
import pandas as pd

uri = f"https://dagshub.com/{os.environ['DAGSHUB_USER']}/{os.environ['DAGSHUB_REPO']}.mlflow"
mlflow.set_tracking_uri(uri)
model = mlflow.sklearn.load_model("models:/PIAS_Churn_Team_Registry@champion")
customer = pd.DataFrame([{"tenure_months": 6, "monthly_spend": 85,
                          "support_tickets": 3, "days_since_login": 12}])
print("Predicted outcome:", int(model.predict(customer)[0]))
