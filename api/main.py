"""AutoValue AI REST API."""
import hmac
import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.security import APIKeyHeader
from api.schemas import VehicleInput, PricePrediction, BatchInput, BatchOutput
from configs.settings import MODEL_DIR, API_VERSION
from src.model_service import ModelService, InvalidEstimate

logger = logging.getLogger("autovalue")
key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def create_app(service: ModelService | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if service is not None:
            app.state.service = service
        else:
            try:
                app.state.service = ModelService.from_directory(MODEL_DIR)
                logger.info("AutoValue model loaded successfully")
            except Exception:
                logger.exception("Model startup failed")
                app.state.service = None
        yield
        app.state.service = None

    app = FastAPI(title="AutoValue AI API", version=API_VERSION,
                  description="Historical US used-vehicle asking-price estimates in USD. Not a live market valuation.",
                  lifespan=lifespan)
    app.state.service = service

    def get_service(request: Request) -> ModelService:
        loaded = request.app.state.service
        if loaded is None:
            raise HTTPException(status_code=503, detail="Model unavailable. Check startup logs and model dependencies.")
        return loaded

    def authenticate(key: str | None = Depends(key_header)):
        expected = os.getenv("AUTOVALUE_API_KEY", "")
        if expected and (not key or not hmac.compare_digest(key, expected)):
            raise HTTPException(status_code=401, detail="Valid X-API-Key required")

    @app.get("/")
    def root():
        return {"name": "AutoValue AI", "version": API_VERSION, "docs": "/docs",
                "health": "/health", "predict": "/predict", "batch": "/predict/batch"}

    @app.get("/health")
    def health(request: Request):
        loaded = get_service(request)
        return {"status": "ok", "model_loaded": True, "model": loaded.metadata["model"],
                "version": loaded.metadata["version"]}

    @app.get("/metadata")
    def metadata(loaded: ModelService = Depends(get_service)):
        # Return public model-card fields, not paths, keys, or detailed environment errors.
        return {k: loaded.metadata[k] for k in ("project", "model", "version", "dataset", "target_semantics",
                "training_rows", "test_rows", "test_metrics", "limitations", "currency")}

    @app.get("/schema")
    def schema(loaded: ModelService = Depends(get_service)):
        return loaded.schema

    @app.post("/predict", response_model=PricePrediction, dependencies=[Depends(authenticate)])
    def predict(vehicle: VehicleInput, loaded: ModelService = Depends(get_service)):
        try:
            return loaded.predict(vehicle.model_dump())
        except InvalidEstimate as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Single prediction failed")
            raise HTTPException(status_code=500, detail="Prediction failed") from exc

    @app.post("/predict/batch", response_model=BatchOutput, dependencies=[Depends(authenticate)])
    def predict_batch(batch: BatchInput, loaded: ModelService = Depends(get_service)):
        try:
            rows = loaded.predict_many([item.model_dump() for item in batch.items])
        except Exception as exc:
            logger.exception("Batch prediction failed")
            raise HTTPException(status_code=500, detail="Batch prediction failed") from exc
        return {"count": len(rows), "succeeded": sum(row["error"] is None for row in rows), "results": rows}

    return app

app = create_app()
