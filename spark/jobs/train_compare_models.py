"""
Compara varios enfoques de predicción.
- Random Forest con Spark ML: implementado.
- Prophet: preparado para futura integración.
- ARIMA: preparado para futura integración.

Este script deja una base para registrar métricas y elegir el mejor modelo.
"""

comparison = [
    {
        "model_name": "random_forest",
        "status": "implemented",
        "artifact_path": "/opt/spark/models/random_forest_v1",
    },
    {
        "model_name": "prophet",
        "status": "planned",
        "artifact_path": "/opt/spark/models/prophet_v1.pkl",
    },
    {
        "model_name": "arima",
        "status": "planned",
        "artifact_path": "/opt/spark/models/arima_v1.pkl",
    },
]

for row in comparison:
    print(row)
