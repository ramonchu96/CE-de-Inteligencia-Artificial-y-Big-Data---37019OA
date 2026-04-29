# SuperFresh Forecast

Proyecto de predicción de ventas e inventario con despliegue en Docker.

## Componentes

- **PostgreSQL**: almacenamiento de ventas históricas, predicciones, métricas y catálogo de modelos.
- **FastAPI**: API REST para consultar predicciones históricas, predicción en tiempo real y registro de modelos.
- **Apache Spark**: entrenamiento y procesamiento batch de modelos de Machine Learning.
- **ETL**: carga inicial automatizada desde CSV hacia PostgreSQL.
- **PowerBi**: cuadro de mando conectado a vistas agregadas en PostgreSQL.

## Estructura

```text
superfresh-forecast/
├── docker-compose.yml
├── .env
├── api/
├── spark/
├── etl/
├── data/
├── postgres/
└── README.md
```

## Mejoras añadidas

- Comparador base de modelos con **Random Forest**, y estructura preparada para **Prophet** y **ARIMA**.
- **Persistencia de modelos entrenados** en `spark/models/`.
- Endpoint de **predicción en tiempo real por fecha y producto**.
- **Pipeline ETL automatizado** desde CSV a PostgreSQL.
- **Vistas agregadas** para explotación en PowerBi.

## Requisitos

- Docker
- Docker Compose

## Puesta en marcha

```bash
docker compose up --build -d
```

## Verificación

### Ver contenedores

```bash
docker ps
```

### Probar API

- Salud del sistema: `http://localhost:8000/health`
- Documentación Swagger: `http://localhost:8000/docs`
- Predicciones históricas: `http://localhost:8000/predictions/MANZANA`
- Modelos registrados: `http://localhost:8000/models`


## Ejecutar ETL manualmente

```bash
docker compose run --rm etl
```

## Ejecutar entrenamiento de Spark

Entrar al contenedor:

```bash
docker exec -it superfresh_spark bash
```

Entrenamiento principal y persistencia del modelo:

```bash
spark-submit /opt/spark/jobs/train_model.py
```

Comparación de modelos:

```bash
spark-submit /opt/spark/jobs/train_compare_models.py
```


Estas vistas están diseñadas para conectar Tableau y construir paneles sobre:

- evolución diaria de la demanda
- predicción por producto
- impacto de promociones y clima


### Vistas disponibles para PowerBi

- `vw_daily_demand`
- `vw_prediction_dashboard`
- `vw_weather_impact`



## Variables consideradas

- Historial de ventas
- Promociones
- Temperatura
- Lluvia
- Eventos externos
- Estacionalidad por mes
- Día de la semana

## Métricas del modelo

- MAE
- RMSE
- R²

