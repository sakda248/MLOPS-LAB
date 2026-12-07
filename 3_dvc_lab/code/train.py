# STEP 1 - Read the DVC training output and a YAML parameter.
from pathlib import Path
import pandas as pd
import joblib
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "output"
train = pd.read_csv(out / "train.csv")
algorithm = yaml.safe_load((ROOT / "params.yaml").read_text())["train"]["algorithm"]

# STEP 2 - Train the selected algorithm and save its artifact.
if algorithm == "logistic":
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
elif algorithm == "forest":
    model = RandomForestClassifier(n_estimators=50, random_state=42)
else:
    raise ValueError("Select 'logistic' or 'forest' in params.yaml")
model.fit(train.drop(columns="outcome"), train["outcome"])
joblib.dump(model, out / "model.joblib")
print("Trained:", algorithm)
