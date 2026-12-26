"""Run explicitly with RUN_MODEL_TESTS=1 to verify the real Kaggle pipeline."""
import os
import json
import unittest
from fastapi.testclient import TestClient
from api.main import create_app
from configs.settings import MODEL_DIR
from src.model_service import ModelService
from tests.test_service import SAMPLE

@unittest.skipUnless(os.getenv("RUN_MODEL_TESTS") == "1", "Set RUN_MODEL_TESTS=1 for real model tests")
class TestRealModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = ModelService.from_directory(MODEL_DIR)
        cls.expected = json.loads((MODEL_DIR / "smoke_test.json").read_text())["predicted_price_usd"]

    def test_saved_prediction_matches_kaggle(self):
        prediction = self.service.predict(SAMPLE)
        self.assertAlmostEqual(prediction["predicted_price_usd"], self.expected, delta=0.02)

    def test_api_real_model(self):
        with TestClient(create_app(self.service)) as client:
            response = client.post("/predict", json=SAMPLE)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertAlmostEqual(response.json()["predicted_price_usd"], self.expected, delta=0.02)

    def test_real_batch_matches_singles(self):
        batch = self.service.predict_many([SAMPLE, SAMPLE])
        self.assertTrue(all(row["error"] is None for row in batch))
        self.assertEqual(batch[0]["prediction"], batch[1]["prediction"])
        self.assertAlmostEqual(batch[0]["prediction"]["predicted_price_usd"], self.expected, delta=0.02)
