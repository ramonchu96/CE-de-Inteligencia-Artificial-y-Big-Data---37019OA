FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pandas sqlalchemy psycopg2-binary

COPY run_etl.py /app/run_etl.py

CMD ["python", "/app/run_etl.py"]
