import json
import os
from datetime import datetime

from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import RandomForestRegressor
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, dayofweek, month

ARTIFACT_DIR = "/opt/spark/models/random_forest_v1"
METRICS_FILE = "/opt/spark/models/random_forest_v1_metrics.json"

spark = SparkSession.builder.appName("SuperFreshTraining").getOrCreate()

jdbc_url = "jdbc:postgresql://postgres:5432/superfresh"
properties = {
    "user": "superfresh_user",
    "password": "superfresh_pass",
    "driver": "org.postgresql.Driver",
}

print("Leyendo datos desde PostgreSQL...")
df = spark.read.jdbc(url=jdbc_url, table="sales_history", properties=properties)

prepared = (
    df.withColumn("month", month(col("sale_date")))
    .withColumn("day_of_week", dayofweek(col("sale_date")))
    .fillna({"temperature": 0, "rainfall": 0, "promotion": 0})
)

assembler = VectorAssembler(
    inputCols=["promotion", "temperature", "rainfall", "month", "day_of_week"],
    outputCol="features",
)

data = assembler.transform(prepared).select(
    "features",
    col("units_sold").alias("label"),
    "product_id",
    "sale_date",
)

train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)
model = RandomForestRegressor(featuresCol="features", labelCol="label", numTrees=50)
rf_model = model.fit(train_data)
predictions = rf_model.transform(test_data)

metrics = {
    "model_name": "random_forest",
    "version": "1.0.0",
    "trained_at": datetime.utcnow().isoformat() + "Z",
    "mae": RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="mae").evaluate(predictions),
    "rmse": RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="rmse").evaluate(predictions),
    "r2": RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="r2").evaluate(predictions),
}

os.makedirs(os.path.dirname(ARTIFACT_DIR), exist_ok=True)
rf_model.write().overwrite().save(ARTIFACT_DIR)
with open(METRICS_FILE, "w", encoding="utf-8") as fh:
    json.dump(metrics, fh, indent=2, ensure_ascii=False)

print(json.dumps(metrics, indent=2, ensure_ascii=False))
print(f"Modelo persistido en {ARTIFACT_DIR}")

spark.stop()
