from sqlalchemy import Column, Date, DateTime, Float, Integer, String, Text, func

from .database import Base


class SalesHistory(Base):
    __tablename__ = "sales_history"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, nullable=False, index=True)
    sale_date = Column(Date, nullable=False, index=True)
    units_sold = Column(Integer, nullable=False)
    promotion = Column(Integer, default=0)
    temperature = Column(Float, nullable=True)
    rainfall = Column(Float, nullable=True)
    event_type = Column(String, nullable=True)


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, nullable=False, index=True)
    prediction_date = Column(Date, nullable=False, index=True)
    predicted_units = Column(Float, nullable=False)
    model_name = Column(String, nullable=False, index=True)
    mae = Column(Float, nullable=True)
    rmse = Column(Float, nullable=True)
    r2 = Column(Float, nullable=True)


class ModelRegistry(Base):
    __tablename__ = "model_registry"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String, nullable=False, index=True)
    version = Column(String, nullable=False)
    artifact_path = Column(Text, nullable=False)
    framework = Column(String, nullable=False)
    target = Column(String, nullable=False, default="units_sold")
    mae = Column(Float, nullable=True)
    rmse = Column(Float, nullable=True)
    r2 = Column(Float, nullable=True)
    status = Column(String, nullable=False, default="trained")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
