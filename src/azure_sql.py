"""Connection helper for the Azure SQL database."""

import os 
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
REQUIRED_VARS = [
    "AZURE_SQL_SERVER",
    "AZURE_SQL_DATABASE",
    "AZURE_SQL_USER",
    "AZURE_SQL_PASSWORD",
]

def get_azure_sql_engine():
    load_dotenv(ENV_FILE)
    missing = [name for name in REQUIRED_VARS if not os.getenv(name)]
    if missing:
        raise ValueError(f"Missing in .env: {','.join(missing)}")

    url = URL.create(
        drivername="mssql+pyodbc",
        username=os.getenv("AZURE_SQL_USER"),
        password=os.getenv("AZURE_SQL_PASSWORD"),
        host=os.getenv("AZURE_SQL_SERVER"),
        port=1433,
        database=os.getenv("AZURE_SQL_DATABASE"),
        query={
            "driver": "ODBC Driver 18 for SQL Server",
            "Encrypt": "yes",
            "TrustServerCertificate": "no",
            
        }
    )
    return create_engine(url, connect_args={"timeout": 60}, fast_executemany=True)

if __name__ == "__main__":
    engine = get_azure_sql_engine()
    with engine.connect() as connection:
        version= connection.execute(text("SELECT @@VERSION")).scalar()
    print("Connected to Azure SQL!")
    print(version.splitlines()[0])    