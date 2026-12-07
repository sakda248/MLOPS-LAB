# STEP 1 - Load data tracked by DVC.
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
data = pd.read_csv(ROOT / "data/raw/data.csv")

# STEP 2 - Create repeatable train and test outputs.
train, test = train_test_split(data, test_size=0.25, random_state=42, stratify=data["outcome"])
out = ROOT / "output"
out.mkdir(exist_ok=True)
train.to_csv(out / "train.csv", index=False)
test.to_csv(out / "test.csv", index=False)
print("Preprocess:", len(train), len(test))
