# STEP 1 - Load a saved local model.
from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
model = joblib.load(ROOT / "2_mlflow_lab/output/logistic.joblib")  # Trusted workshop file.

# STEP 2 - Predict a new record using the same feature types.
student = pd.DataFrame([{"study_hours_weekly": 12, "attendance_pct": 90,
    "assignments_completed_pct": 85, "practice_quiz_avg": 78}]).astype("float64")
print("Predicted outcome:", int(model.predict(student)[0]))
