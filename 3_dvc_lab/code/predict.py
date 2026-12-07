# STEP 1 - Load the model created by the DVC training stage.
from pathlib import Path
import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parents[1]
model = joblib.load(ROOT / "output/model.joblib")

# STEP 2 - Predict one student.
example = pd.DataFrame([{"study_hours_weekly": 12, "attendance_pct": 90,
    "assignments_completed_pct": 85, "practice_quiz_avg": 78}])
print("Predicted outcome:", int(model.predict(example)[0]))
