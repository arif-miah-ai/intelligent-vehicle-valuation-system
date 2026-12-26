import json
import unittest
from pathlib import Path
import numpy as np
from api.schemas import VehicleInput
from src.model_service import ModelService, InvalidEstimate
from configs.settings import ROOT

SCHEMA = json.loads((ROOT / "models/feature_schema.json").read_text())
METADATA = json.loads((ROOT / "models/model_metadata.json").read_text())
SAMPLE = json.loads((ROOT / "models/sample_request.json").read_text())

class ConstantPipeline:
    def __init__(self, value=12345.678):
        self.value = value
        self.feature_names_in_ = np.array(SCHEMA["feature_order"])
        self.last_frame = None

    def predict(self, frame):
        self.last_frame = frame
        return np.full(len(frame), self.value)

class TestService(unittest.TestCase):
    def setUp(self):
        self.model = ConstantPipeline()
        self.service = ModelService(self.model, SCHEMA, METADATA)

    def test_raw_schema_order_and_normalization(self):
        payload = VehicleInput.model_validate({**SAMPLE, "manufacturer": " FORD ", "condition": None}).model_dump()
        result = self.service.predict(payload)
        self.assertEqual(result["predicted_price_usd"], 12345.68)
        self.assertEqual(list(self.model.last_frame.columns), SCHEMA["feature_order"])
        self.assertEqual(self.model.last_frame["manufacturer"].iloc[0], "ford")
        self.assertTrue(np.isnan(self.model.last_frame["size"].iloc[0]))
        self.assertTrue(np.isnan(self.model.last_frame["condition"].iloc[0]))

    def test_negative_estimate_rejected(self):
        self.model.value = -12
        with self.assertRaises(InvalidEstimate):
            self.service.predict(SAMPLE)

    def test_outside_scope_warning(self):
        self.model.value = 150000
        result = self.service.predict(SAMPLE)
        self.assertTrue(any("outside" in warning for warning in result["warnings"]))

    def test_batch_invalid_does_not_become_zero(self):
        self.model.value = -25
        output = self.service.predict_many([SAMPLE, SAMPLE])
        self.assertEqual(len(output), 2)
        self.assertIsNone(output[0]["prediction"])
        self.assertIsNotNone(output[0]["error"])

    def test_nonfinite_estimate_refused(self):
        self.model.value = np.nan
        with self.assertRaises(InvalidEstimate):
            self.service.predict(SAMPLE)

    def test_wrong_feature_order_rejected(self):
        self.model.feature_names_in_ = np.array(list(reversed(SCHEMA["feature_order"])))
        with self.assertRaises(ValueError):
            ModelService(self.model, SCHEMA, METADATA)
