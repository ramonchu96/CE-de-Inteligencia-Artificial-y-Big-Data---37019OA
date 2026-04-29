from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    product_id: str
    prediction_date: date
    predicted_units: float
    model_name: str
    mae: Optional[float] = None
    rmse: Optional[float] = None
    r2: Optional[float] = None

    class Config:
        from_attributes = True


class RealtimePredictionRequest(BaseModel):
    product_id: str = Field(..., description="Código del producto")
    prediction_date: date = Field(..., description="Fecha para la que se solicita la predicción")


class RealtimePredictionResponse(BaseModel):
    product_id: str
    prediction_date: date
    predicted_units: float
    model_name: str
    source: str
    notes: list[str]


class ModelInfoResponse(BaseModel):
    model_name: str
    version: str
    artifact_path: str
    framework: str
    target: str
    mae: Optional[float] = None
    rmse: Optional[float] = None
    r2: Optional[float] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
