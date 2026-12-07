# STEP 1 - Pick a version and build a small, deterministic dataset.
from pathlib import Path
import sys
import pandas as pd

LAB_ROOT = Path(__file__).resolve().parents[3]
version = sys.argv[1] if len(sys.argv) > 1 else "v1"
if version not in {"v1", "v2"}:
    raise SystemExit("Choose v1 or v2")
data = pd.read_csv(LAB_ROOT / "data/raw/data.csv")
# STEP 2 - Save a different number of records for each version.
count = 20 if version == "v1" else 30
out = LAB_ROOT / "version_demo/student_data.csv"
out.parent.mkdir(exist_ok=True)
data.head(count).to_csv(out, index=False)
print(version, "rows:", count, "saved:", out)
