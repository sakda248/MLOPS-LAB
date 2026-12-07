# STEP 1 - Load the shared dataset.
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[2]
data = pd.read_csv(ROOT / "2_mlflow_lab/data/raw/data.csv")

# STEP 2 - Save the same held-out test set for both algorithms.
train, test = train_test_split(data, test_size=0.25, random_state=42, stratify=data["outcome"])
out = ROOT / "2_mlflow_lab/output"
out.mkdir(exist_ok=True)
train.to_csv(out / "train.csv", index=False)
test.to_csv(out / "test.csv", index=False)
print("Train:", len(train), "Test:", len(test))
