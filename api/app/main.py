from datetime import date
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from .database import Base, SessionLocal, engine
from .models import ModelRegistry, Prediction
from .schemas import (
    ModelInfoResponse,
    PredictionResponse,
    RealtimePredictionRequest,
    RealtimePredictionResponse,
)
from .services.prediction_service import get_or_build_realtime_prediction

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SuperFresh Forecast API",
    description="API para consultar predicciones de demanda, modelos, estado del sistema y datos para Power BI.",
    version="2.0.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {
        "project": "SuperFresh Forecast",
        "docs": "/docs",
        "health": "/health",
        "predictions": "/predictions/{product_id}",
        "realtime_predict": "/predict/realtime",
        "models": "/models",
        "powerbi": {
            "daily_demand": "/powerbi/daily-demand",
            "predictions": "/powerbi/predictions",
            "actual_vs_prediction": "/powerbi/actual-vs-prediction",
            "model_performance": "/powerbi/model-performance",
            "inventory_alerts": "/powerbi/inventory-alerts",
        },
    }


@app.get("/predictions/{product_id}", response_model=list[PredictionResponse])
def get_predictions(product_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(Prediction)
        .filter(Prediction.product_id == product_id)
        .order_by(Prediction.prediction_date.asc())
        .all()
    )
    if not rows:
        raise HTTPException(
            status_code=404,
            detail="No hay predicciones disponibles para este producto",
        )
    return rows


@app.post("/predict/realtime", response_model=RealtimePredictionResponse)
def predict_realtime(payload: RealtimePredictionRequest, db: Session = Depends(get_db)):
    result = get_or_build_realtime_prediction(
        db=db,
        product_id=payload.product_id,
        prediction_date=payload.prediction_date,
    )
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No hay histórico suficiente para generar una predicción para ese producto.",
        )
    return result


@app.get("/models", response_model=list[ModelInfoResponse])
def list_models(db: Session = Depends(get_db)):
    rows = db.query(ModelRegistry).order_by(ModelRegistry.created_at.desc()).all()
    return rows


# ============================================================
# ENDPOINTS PARA POWER BI
# ============================================================

@app.get("/powerbi/sales-history")
def get_sales_history(
    product_id: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    query = """
        SELECT
            sale_date,
            product_id,
            SUM(units_sold) AS total_units
        FROM sales_history
        WHERE 1 = 1
    """

    params = {}

    if product_id:
        query += " AND product_id = :product_id"
        params["product_id"] = product_id

    if date_from:
        query += " AND sale_date >= :date_from"
        params["date_from"] = date_from

    if date_to:
        query += " AND sale_date <= :date_to"
        params["date_to"] = date_to

    query += """
        GROUP BY sale_date, product_id
        ORDER BY sale_date, product_id
    """

    result = db.execute(text(query), params).mappings().all()
    return list(result)

@app.get("/daily-demand")
def get_daily_demand(
    product_id: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    query = """
        SELECT
            sale_date,
            product_id,
            total_units,
            avg_temperature,
            avg_rainfall,
            had_promotion
        FROM vw_daily_demand
        WHERE 1 = 1
    """

    params = {}

    if product_id:
        query += " AND product_id = :product_id"
        params["product_id"] = product_id

    if date_from:
        query += " AND sale_date >= :date_from"
        params["date_from"] = date_from

    if date_to:
        query += " AND sale_date <= :date_to"
        params["date_to"] = date_to

    query += " ORDER BY sale_date, product_id"

    result = db.execute(text(query), params).mappings().all()
    return list(result)


@app.get("/predictions")
def get_prediction_dashboard(
    product_id: Optional[str] = Query(None),
    model_name: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    query = """
        SELECT
            product_id,
            prediction_date,
            predicted_units,
            model_name,
            mae,
            rmse,
            r2
        FROM vw_prediction_dashboard
        WHERE 1 = 1
    """

    params = {}

    if product_id:
        query += " AND product_id = :product_id"
        params["product_id"] = product_id

    if model_name:
        query += " AND model_name = :model_name"
        params["model_name"] = model_name

    if date_from:
        query += " AND prediction_date >= :date_from"
        params["date_from"] = date_from

    if date_to:
        query += " AND prediction_date <= :date_to"
        params["date_to"] = date_to

    query += " ORDER BY prediction_date, product_id"

    result = db.execute(text(query), params).mappings().all()
    return list(result)


@app.get("/powerbi/weather-impact")
def get_weather_impact(
    product_id: Optional[str] = Query(None),
    temperature_category: Optional[str] = Query(None),
    rainfall_category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = """
        SELECT
            product_id,
            sale_date,
            units_sold,
            temperature,
            rainfall,
            temperature_category,
            rainfall_category
        FROM vw_weather_impact
        WHERE 1 = 1
    """

    params = {}

    if product_id:
        query += " AND product_id = :product_id"
        params["product_id"] = product_id

    if temperature_category:
        query += " AND temperature_category = :temperature_category"
        params["temperature_category"] = temperature_category

    if rainfall_category:
        query += " AND rainfall_category = :rainfall_category"
        params["rainfall_category"] = rainfall_category

    query += " ORDER BY sale_date, product_id"

    result = db.execute(text(query), params).mappings().all()
    return list(result)