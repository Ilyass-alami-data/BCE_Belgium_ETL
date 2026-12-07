import os 
import time 
import pandas as pd 
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

PROCESSED_DIR = "data/processed"

# Load order matters: dimensions first, fact last (foreign keys)
LOAD_ORDER = [
    "dim_location",
    "dim_nace",
    "dim_enterprise",
    "fact_enterprise_activity",
]

def get_engine():
    """Create a SQLAlchemy engine from the settings stored in .env."""
    load_dotenv()
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
    )
    return create_engine(url)

def  truncate_tables(engine):
    """Empty all tables so the load can be re-run safely."""
    tables = ", ".join(reversed(LOAD_ORDER))
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE table {tables};"))
    print(f" - Truncated: {tables}")

def load_table(engine, table_name):
     """Read one processed CSV and append its rows into the PostgreSQL table."""
     csv_path = os.path.join(PROCESSED_DIR, f"{table_name}.csv")
     df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])
     df.to_sql(
         table_name,
         engine,
         if_exists="append",
         index=False,
         method="multi",
         chunksize=1000,
     )
     print(f" - {table_name}: {len(df):,} rows loaded ")
     return len(df)

def run_load():
    """Load the 4 star-schema tables into PostgreSQL in the right order."""
    start = time.time()
    engine = get_engine()

    print("[1/2] Emptying tables...")
    truncate_tables(engine)

    print("[2/2] Loading tables...")
    for table_name in LOAD_ORDER:
        load_table(engine, table_name)

    elapsed = time.time() - start 
    print(f"Load finished in {elapsed:.1f} s")

if __name__ == "__main__":
    run_load()