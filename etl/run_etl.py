import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://superfresh_user:superfresh_pass@postgres:5432/superfresh")
CSV_PATH = Path(os.getenv("ETL_SOURCE_FILE", "/data/sales_history.csv"))
CSV_PREDICTION_PATH = Path(os.getenv("ETL_SOURCE_FILE", "/data/predictions.csv"))


def main():
    if not CSV_PATH.exists():
        print(f"No existe fichero ETL en {CSV_PATH}. Se omite la carga inicial.")
        return

    engine = create_engine(DATABASE_URL)
    df = pd.read_csv(CSV_PATH)
    df.to_sql("sales_history", engine, if_exists="append", index=False)
    print(f"ETL completado. Filas cargadas: {len(df)}")
    
    if CSV_PREDICTION_PATH.exists():
        df = pd.read_csv(CSV_PREDICTION_PATH)
        df.to_sql("predictions", engine, if_exists="append", index=False)
        print(f"ETL completado. Filas cargadas: {len(df)}")
    else:
        print(f"No existe fichero ETL en {CSV_PREDICTION_PATH}. Se omite la carga de predicciones.")

if __name__ == "__main__":
    main()
