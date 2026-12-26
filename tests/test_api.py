import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from api.main import create_app
from src.model_service import ModelService
from tests.test_service import ConstantPipeline, SCHEMA, METADATA, SAMPLE

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.pipeline = ConstantPipeline()
        self.service = ModelService(self.pipeline, SCHEMA, METADATA)
        self.client_context = TestClient(create_app(self.service))
        self.client = self.client_context.__enter__()
        self.addCleanup(self.client_context.__exit__, None, None, None)
        self.key_patch = patch.dict("os.environ", {"AUTOVALUE_API_KEY": ""})
        self.key_patch.start()
        self.addCleanup(self.key_patch.stop)

    def test_health_and_metadata(self):
        self.assertEqual(self.client.get("/health").json()["model_loaded"], True)
        self.assertEqual(self.client.get("/metadata").json()["model"], "LightGBM")
        self.assertEqual(self.client.get("/schema").status_code, 200)
        self.assertEqual(self.client.get("/openapi.json").status_code, 200)

    def test_predict(self):
        response = self.client.post("/predict", json=SAMPLE)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["predicted_price_usd"], 12345.68)

    def test_invalid_year(self):
        self.assertEqual(self.client.post("/predict", json={**SAMPLE, "year": 2025}).status_code, 422)

    def test_invalid_odometer(self):
        self.assertEqual(self.client.post("/predict", json={**SAMPLE, "odometer": -1}).status_code, 422)

    def test_unknown_extra_input(self):
        self.assertEqual(self.client.post("/predict", json={**SAMPLE, "price": 12000}).status_code, 422)

    def test_missing_required_feature(self):
        self.assertEqual(self.client.post("/predict", json={"year": 2014}).status_code, 422)

    def test_size_not_supported(self):
        self.assertEqual(self.client.post("/predict", json={**SAMPLE, "size": "compact"}).status_code, 422)

    def test_invalid_state(self):
        self.assertEqual(self.client.post("/predict", json={**SAMPLE, "state": "bd"}).status_code, 422)

    def test_negative_rejected(self):
        self.pipeline.value = -100
        self.assertEqual(self.client.post("/predict", json=SAMPLE).status_code, 422)

    def test_batch(self):
        response = self.client.post("/predict/batch", json={"items": [SAMPLE, SAMPLE]})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["succeeded"], 2)
        self.assertEqual(response.json()["results"][1]["index"], 1)

    def test_batch_size_limit(self):
        self.assertEqual(self.client.post("/predict/batch", json={"items": [SAMPLE] * 101}).status_code, 422)

    def test_api_key(self):
        with patch.dict("os.environ", {"AUTOVALUE_API_KEY": "test-secret"}):
            self.assertEqual(self.client.post("/predict", json=SAMPLE).status_code, 401)
            self.assertEqual(self.client.post("/predict", json=SAMPLE, headers={"X-API-Key": "wrong"}).status_code, 401)
            self.assertEqual(self.client.post("/predict", json=SAMPLE, headers={"X-API-Key": "test-secret"}).status_code, 200)
