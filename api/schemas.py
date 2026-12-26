"""Strict validation matching the model's historical training domain."""
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, field_validator
from configs.settings import MAX_BATCH_SIZE

Category = Annotated[str, Field(max_length=160)]
US_STATES = frozenset("al ak az ar ca co ct de dc fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy".split())

class VehicleInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    year: int = Field(ge=1980, le=2022, strict=True, description="Model year")
    odometer: float = Field(ge=0, le=300000, strict=True, allow_inf_nan=False, description="Odometer in miles")
    manufacturer: Category | None = None
    model: Category | None = None
    condition: Category | None = None
    cylinders: Category | None = None
    fuel: Category | None = None
    title_status: Category | None = None
    transmission: Category | None = None
    drive: Category | None = None
    size: None = Field(default=None, description="Always null: entirely missing in training data")
    type: Category | None = None
    paint_color: Category | None = None
    state: Category | None = None

    @field_validator("manufacturer", "model", "condition", "cylinders", "fuel",
                     "title_status", "transmission", "drive", "type", "paint_color", "state", mode="before")
    @classmethod
    def normalize_category(cls, value):
        if not isinstance(value, str):
            return value
        value = value.strip().lower()
        return None if value in {"", "nan", "none", "null", "n/a", "na"} else value

    @field_validator("state")
    @classmethod
    def valid_state(cls, value):
        if value is not None and value not in US_STATES:
            raise ValueError("Use a two-letter US state code or null")
        return value

class PricePrediction(BaseModel):
    predicted_price_usd: float = Field(gt=0)
    currency: str = "USD"
    model: str
    model_version: str
    warnings: list[str]

class BatchInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[VehicleInput] = Field(min_length=1, max_length=MAX_BATCH_SIZE)

class BatchRow(BaseModel):
    index: int
    prediction: PricePrediction | None = None
    error: str | None = None

class BatchOutput(BaseModel):
    count: int
    succeeded: int
    results: list[BatchRow]
