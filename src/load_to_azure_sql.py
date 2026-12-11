"""Load the processed BCE CSV files into the Azure SQL database."""

from pathlib import Path
import pandas as pd 
from sqlalchemy import text

from azure_sql import get_azure_sql_engine

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

def load_processed_files():
    engine = get_azure_sql_engine()

    csv_files = sorted(PROCESSED_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"Ni CSV file found in {PROCESSED_DIR}")

    for file_path in csv_files:
        table_name = file_path.stem
        df = pd.read_csv(file_path)
        print(f"Loading {len(df)} rows into {table_name}...")
        df.to_sql(table_name, engine, if_exists="replace", index=False, chunksize=1000)

    with engine.connect() as connection:
        for file_path in csv_files:
            table_name = file_path.stem
            count = connection.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
            print(f"Check: {table_name} has {count} rows in Azure SQL")


if __name__ == "__main__":
    load_processed_files()