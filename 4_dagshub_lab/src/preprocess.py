from pathlib import Path
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

DATA = Path("data/raw/customer_churn.csv")
params = yaml.safe_load(Path("params.yaml").read_text())["preprocess"]
df = pd.read_csv(DATA)

train, test = train_test_split(
    df, test_size=params["test_size"],
    random_state=params["random_state"], stratify=df["outcome"]
)
Path("data/processed").mkdir(parents=True, exist_ok=True)
train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)
print(f"Train: {len(train)} rows | Test: {len(test)} rows")
