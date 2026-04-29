CREATE TABLE IF NOT EXISTS sales_history (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) NOT NULL,
    sale_date DATE NOT NULL,
    units_sold INT NOT NULL,
    promotion INT DEFAULT 0,
    temperature NUMERIC(5,2),
    rainfall NUMERIC(5,2),
    event_type VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) NOT NULL,
    prediction_date DATE NOT NULL,
    predicted_units NUMERIC(10,2) NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    mae NUMERIC(10,4),
    rmse NUMERIC(10,4),
    r2 NUMERIC(10,4)
);

CREATE TABLE IF NOT EXISTS model_registry (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    version VARCHAR(30) NOT NULL,
    artifact_path TEXT NOT NULL,
    framework VARCHAR(50) NOT NULL,
    target VARCHAR(100) NOT NULL DEFAULT 'units_sold',
    mae NUMERIC(10,4),
    rmse NUMERIC(10,4),
    r2 NUMERIC(10,4),
    status VARCHAR(30) NOT NULL DEFAULT 'trained',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE VIEW vw_daily_demand AS
SELECT
    sale_date,
    product_id,
    SUM(units_sold) AS total_units,
    AVG(temperature) AS avg_temperature,
    AVG(rainfall) AS avg_rainfall,
    MAX(promotion) AS had_promotion
FROM sales_history
GROUP BY sale_date, product_id;

CREATE OR REPLACE VIEW vw_prediction_dashboard AS
SELECT
    p.product_id,
    p.prediction_date,
    p.predicted_units,
    p.model_name,
    p.mae,
    p.rmse,
    p.r2
FROM predictions p;


CREATE OR REPLACE VIEW vw_weather_impact AS
SELECT
    product_id,
    sale_date,
    units_sold,
    temperature,
    rainfall,
    CASE
        WHEN temperature >= 28 THEN 'Calor'
        WHEN temperature <= 10 THEN 'Frío'
        ELSE 'Templado'
    END AS temperature_category,
    CASE
        WHEN rainfall > 10 THEN 'Lluvia fuerte'
        WHEN rainfall > 0 THEN 'Lluvia ligera'
        ELSE 'Sin lluvia'
    END AS rainfall_category
FROM sales_history;