"""Runtime configuration; secrets are read from environment only."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = Path(os.getenv("AUTOVALUE_MODEL_DIR", str(ROOT / "models")))
MAX_BATCH_SIZE = 100
API_VERSION = "1.0.0"
