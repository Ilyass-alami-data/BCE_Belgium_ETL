from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

# Paths inside the Airflow container (see volumes in docker-compose.yml)
PROJECT_DIR = "/opt/project"
VENV_BIN = "/home/airflow/project_venv/bin"
DBT_DIR = f"{PROJECT_DIR}/bce_dbt"
DBT_PROFILES_DIR = f"{PROJECT_DIR}/airflow/dbt_profiles"

with DAG(
    dag_id="bce_belgium_pipeline",
    description="BCE Belgium ETL: extract/transform, load to PostgreSQL, dbt run and test",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["bce", "etl", "dbt"],
) as dag:

     # 1. Extract raw BCE CSVs and build the star schema (exports clean CSVs)
     extract_transform = BashOperator(
          task_id="extract_transform",
          bash_command=f"cd {PROJECT_DIR} && {VENV_BIN}/python src/pipeline.py",      
     )

    # 2. Load the clean CSVs into PostgreSQL (schema public)
     load_to_postgres = BashOperator(
          task_id="load_to_postgres",
          bash_command=f"cd {PROJECT_DIR} && {VENV_BIN}/python  src/load.py",        
    )

     # 3. Build the dbt marts (schema analytics)
     dbt_run = BashOperator(
          task_id="dbt_run",
          bash_command=f"cd {DBT_DIR} && {VENV_BIN}/dbt run --profiles-dir {DBT_PROFILES_DIR}",
     )
 
    # 4. Run the dbt data tests
     dbt_test = BashOperator(
          task_id = "dbt_test",
          bash_command=f"cd {DBT_DIR} && {VENV_BIN}/dbt test --profiles-dir {DBT_PROFILES_DIR}",         
    )

    # Task order
     extract_transform >> load_to_postgres >> dbt_run >> dbt_test
