"""Load the actual Kaggle pipeline once, then serve validated raw features."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from threading import Lock
import numpy as np
import pandas as pd
import joblib

class InvalidEstimate(ValueError):
    """The model did not return a usable positive price."""

class ModelService:
    def __init__(self, pipeline, schema: dict, metadata: dict):
        self.pipeline = pipeline
        self.schema = schema
        self.metadata = metadata
        self._lock = Lock()
        self.features = schema["feature_order"]
        if not callable(getattr(pipeline, "predict", None)):
            raise TypeError("Artifact is not a prediction pipeline")
        observed = getattr(pipeline, "feature_names_in_", None)
        if observed is not None and list(observed) != self.features:
            raise ValueError("Model feature order does not match feature_schema.json")

    @classmethod
    def from_directory(cls, root: Path) -> "ModelService":
        root = Path(root)
        # A checksum catches accidental corruption; it is not authentication.
        manifest = json.loads((root / "sha256_manifest.json").read_text(encoding="utf-8"))
        for name in ("best_model.joblib", "feature_schema.json", "model_metadata.json"):
            path = root / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != manifest.get(name):
                raise ValueError(f"Artifact checksum mismatch: {name}")
        schema = json.loads((root / "feature_schema.json").read_text(encoding="utf-8"))
        metadata = json.loads((root / "model_metadata.json").read_text(encoding="utf-8"))
        # Load ONLY the trusted, locally supplied Kaggle export.
        return cls(joblib.load(root / "best_model.joblib"), schema, metadata)

    def _frame(self, payloads: list[dict]) -> pd.DataFrame:
        rows = []
        for payload in payloads:
            row = {}
            for col in self.schema["numeric_features"]:
                value = payload.get(col)
                row[col] = np.nan if value is None else float(value)
            for col in self.schema["categorical_features"]:
                value = payload.get(col)
                text = "" if value is None else str(value).strip().lower()
                row[col] = np.nan if text in {"", "nan", "none", "null", "n/a", "na"} else text
            rows.append(row)
        frame = pd.DataFrame(rows, columns=self.features)
        # Preserve categorical dtype even when a column is entirely missing.
        for col in self.schema["categorical_features"]:
            frame[col] = frame[col].astype(object)
        return frame

    def _format(self, raw: float, payload: dict) -> dict:
        # Refuse invalid estimates rather than silently clip to a fabricated price.
        if not np.isfinite(raw) or raw <= 0 or round(float(raw), 2) <= 0:
            raise InvalidEstimate("The model could not produce a positive finite estimate for this vehicle.")
        warnings = []
        low, high = self.schema["scope"]["price_training_range"]
        if not low <= raw <= high:
            warnings.append("Estimate is outside the historical target training range.")
        if not payload.get("manufacturer") or not payload.get("model"):
            warnings.append("Manufacturer or model is missing; estimate may be less reliable.")
        provided = sum(payload.get(c) is not None for c in self.schema["categorical_features"] if c != "size")
        if provided < 5:
            warnings.append("Few vehicle details supplied; add more details for a more informative estimate.")
        return {"predicted_price_usd": round(float(raw), 2), "currency": "USD",
                "model": self.metadata["model"], "model_version": self.metadata["version"],
                "warnings": warnings}

    def predict_many(self, payloads: list[dict]) -> list[dict]:
        if not payloads:
            return []
        frame = self._frame(payloads)
        with self._lock:
            raw = np.asarray(self.pipeline.predict(frame), dtype=float).reshape(-1)
        if len(raw) != len(payloads):
            raise RuntimeError("Unexpected number of model predictions")
        results = []
        for i, (value, payload) in enumerate(zip(raw, payloads)):
            try:
                results.append({"index": i, "prediction": self._format(float(value), payload), "error": None})
            except InvalidEstimate as exc:
                results.append({"index": i, "prediction": None, "error": str(exc)})
        return results

    def predict(self, payload: dict) -> dict:
        row = self.predict_many([payload])[0]
        if row["error"]:
            raise InvalidEstimate(row["error"])
        return row["prediction"]
