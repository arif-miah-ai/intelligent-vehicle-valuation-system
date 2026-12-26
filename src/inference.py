"""Local CLI: python -m src.inference [path/to/request.json]."""
import argparse
import json
from pathlib import Path
from api.schemas import VehicleInput
from configs.settings import MODEL_DIR
from src.model_service import ModelService

def main():
    parser = argparse.ArgumentParser(description="AutoValue AI local prediction")
    parser.add_argument("request", type=Path, nargs="?", default=MODEL_DIR / "sample_request.json")
    args = parser.parse_args()
    payload = VehicleInput.model_validate_json(args.request.read_text(encoding="utf-8"))
    service = ModelService.from_directory(MODEL_DIR)
    print(json.dumps(service.predict(payload.model_dump()), indent=2))

if __name__ == "__main__":
    main()
