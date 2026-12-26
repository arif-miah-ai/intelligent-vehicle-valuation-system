# AutoValue AI - local inference helper. Load only trusted artifacts.
import json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / "feature_schema.json").read_text())
MODEL = joblib.load(HERE / "best_model.joblib")

def predict_price(payload: dict) -> float:
    row = {}
    for c in SCHEMA["numeric_features"]:
        value = payload.get(c)
        if value is None:
            row[c] = np.nan
            continue
        if isinstance(value, bool):
            raise ValueError(f"{c} must be numeric")
        number = float(value)
        lo, hi = SCHEMA["scope"]["year_range" if c == "year" else "odometer_range"]
        if not np.isfinite(number) or not lo <= number <= hi:
            raise ValueError(f"{c} outside supported range [{lo}, {hi}]")
        if c == "year" and not number.is_integer():
            raise ValueError("year must be an integer")
        row[c] = number
    for c in SCHEMA["categorical_features"]:
        value = payload.get(c)
        if value is not None and not isinstance(value, str):
            raise ValueError(f"{c} must be a string or null")
        value = "" if value is None else value.strip().lower()
        row[c] = np.nan if value in {"", "nan", "none", "null", "n/a", "na"} else value
    result = float(MODEL.predict(pd.DataFrame([row], columns=SCHEMA["feature_order"]))[0])
    if not np.isfinite(result):
        raise RuntimeError("Nonfinite model output")
    return result

if __name__ == "__main__":
    print(json.dumps({"predicted_price_usd": predict_price(json.loads(
        (HERE / "sample_request.json").read_text()))}, indent=2))
