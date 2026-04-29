from __future__ import annotations

from datetime import date

from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from ..models import Prediction, SalesHistory


def _historical_average_for_date(db: Session, product_id: str, prediction_date: date) -> float | None:
    month = prediction_date.month
    weekday = prediction_date.isoweekday() % 7 + 1

    result = (
        db.query(func.avg(SalesHistory.units_sold))
        .filter(SalesHistory.product_id == product_id)
        .filter(extract("month", SalesHistory.sale_date) == month)
        .filter(extract("dow", SalesHistory.sale_date) == weekday - 1)
        .scalar()
    )
    if result is not None:
        return float(result)

    fallback = (
        db.query(func.avg(SalesHistory.units_sold))
        .filter(SalesHistory.product_id == product_id)
        .scalar()
    )
    return float(fallback) if fallback is not None else None


def get_or_build_realtime_prediction(db: Session, product_id: str, prediction_date: date) -> dict | None:
    stored = (
        db.query(Prediction)
        .filter(Prediction.product_id == product_id)
        .filter(Prediction.prediction_date == prediction_date)
        .order_by(Prediction.id.desc())
        .first()
    )
    if stored:
        return {
            "product_id": stored.product_id,
            "prediction_date": stored.prediction_date,
            "predicted_units": float(stored.predicted_units),
            "model_name": stored.model_name,
            "source": "stored_prediction",
            "notes": ["Predicción recuperada desde la tabla predictions."],
        }

    historical_avg = _historical_average_for_date(db, product_id, prediction_date)
    if historical_avg is None:
        return None

    return {
        "product_id": product_id,
        "prediction_date": prediction_date,
        "predicted_units": round(historical_avg, 2),
        "model_name": "historical_baseline",
        "source": "computed_fallback",
        "notes": [
            "No existía predicción persistida para la fecha solicitada.",
            "Se devolvió una estimación basada en media histórica por mes y día de la semana.",
        ],
    }
