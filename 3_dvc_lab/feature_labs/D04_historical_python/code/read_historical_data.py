# STEP 1 - Choose the saved revision, not a made-up DVC version number.
from pathlib import Path
import sys
import dvc.api
import pandas as pd

LAB_ROOT = Path(__file__).resolve().parents[3]
revision = sys.argv[1] if len(sys.argv) > 1 else "dvc-demo-v1"
path = "version_demo/student_data.csv"
# STEP 2 - Load content for that Git revision directly.
with dvc.api.open(path=path, repo=str(LAB_ROOT), rev=revision, mode="r") as stream:
    dataset = pd.read_csv(stream)
print("Revision:", revision)
print("Rows:", len(dataset))
print(dataset.head(3).to_string(index=False))
