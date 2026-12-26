"""Presentation-only data and output transforms. No inference in the frontend."""
from pathlib import Path
import json
import math
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "models/feature_schema.json").read_text(encoding="utf-8"))
META = json.loads((ROOT / "models/model_metadata.json").read_text(encoding="utf-8"))
SAMPLE = json.loads((ROOT / "models/sample_request.json").read_text(encoding="utf-8"))
OPTIONS = SCHEMA["category_examples_top_30"]
STATES = "al ak az ar ca co ct de dc fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy".split()
FIELDS = SCHEMA["feature_order"]
DEFAULT = {**SAMPLE, "type": "pickup"}
EMPTY = {**dict.fromkeys(FIELDS), "year": 2014, "odometer": 100000}
HISTORY_LIMIT = 100
MISSING = {"", "nan", "none", "null", "n/a", "na"}
FEATURE_LABELS = {"year":"Model year", "odometer":"Mileage", "type":"Body type", "drive":"Drivetrain", "state":"US state",
                  "title_status":"Title status", "paint_color":"Paint color"}

def money(value):
    return f"${float(value):,.2f}"

def vehicle_name(payload):
    return " ".join(str(v) for v in (payload.get("year"), payload.get("manufacturer"), payload.get("model")) if v is not None).strip().title() or "Vehicle"

def normalize_payload(row):
    """Strict JSON-compatible payload matching the existing API schema."""
    if set(row) - set(FIELDS):
        raise ValueError("Unknown vehicle fields: " + ", ".join(sorted(set(row) - set(FIELDS))))
    payload = {}
    for field in FIELDS:
        value = row.get(field)
        if pd.isna(value):
            value = None
        if field in ("year", "odometer"):
            if value is None or isinstance(value, bool):
                raise ValueError(f"{field} is required and must be numeric.")
            try:
                value = float(value)
            except (ValueError, TypeError):
                raise ValueError(f"{field} must be numeric.") from None
            lo, hi = SCHEMA["scope"]["year_range" if field == "year" else "odometer_range"]
            if not math.isfinite(value) or not lo <= value <= hi:
                raise ValueError(f"{field} must be between {lo} and {hi}.")
            if field == "year":
                if not value.is_integer():
                    raise ValueError("year must be a whole number.")
                value = int(value)
        elif field == "size":
            if value is not None and str(value).strip().lower() not in MISSING:
                raise ValueError("size must be empty: the model was not trained with size data.")
            value = None
        else:
            value = None if value is None else str(value).strip().lower()
            if value in MISSING:
                value = None
            if value is not None and len(value) > 160:
                raise ValueError(f"{field} must contain at most 160 characters.")
            if field == "state" and value is not None and value not in STATES:
                raise ValueError("state must be a two-letter US state code or blank.")
        payload[field] = value
    return payload

def csv_payloads(df):
    if not 1 <= len(df) <= 100:
        raise ValueError("CSV must contain between 1 and 100 vehicle rows.")
    if not {"year","odometer"}.issubset(df.columns):
        raise ValueError("CSV requires year and odometer columns.")
    extra = set(df.columns) - set(FIELDS)
    if extra:
        raise ValueError("Unsupported columns: " + ", ".join(sorted(extra)))
    payloads, errors, positions = [], [], []
    for i, row in enumerate(df.to_dict("records"), 1):
        try:
            payloads.append(normalize_payload(row))
            positions.append(i)
        except ValueError as exc:
            errors.append({"row": i, "vehicle": vehicle_name(row), "estimated_usd": None, "warnings": "", "error": str(exc)})
    return payloads, errors, positions

def batch_table(result, payloads, positions=None):
    """Join API-indexed batch outputs to source records. Preserve failures."""
    positions = positions or list(range(1,len(payloads)+1))
    records = []
    for row in result["results"]:
        index = row["index"]
        p = row.get("prediction")
        records.append({"row": positions[index], "vehicle": vehicle_name(payloads[index]),
                        "estimated_usd": p["predicted_price_usd"] if p else None,
                        "warnings": "; ".join(p.get("warnings", [])) if p else "",
                        "error": row.get("error") or ""})
    return pd.DataFrame(records)

def csv_bytes(frame):
    # Avoid spreadsheet formula execution in exported user-entered strings.
    frame = frame.copy()
    for col in frame.select_dtypes(include=["object","string"]).columns:
        frame[col] = frame[col].map(lambda v: "'" + v if isinstance(v,str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    return frame.to_csv(index=False).encode("utf-8-sig")

def scenarios(base, feature, values):
    return [normalize_payload({**base, feature: val}) for val in values]

def load_report(name):
    return pd.read_csv(ROOT / "results" / name)
