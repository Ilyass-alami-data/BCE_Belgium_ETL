# Start from the official Airflow image (Airflow is already installed)
FROM apache/airflow:3.4.0-python3.12

# Copy the project's dependency list into the image
COPY requirements.txt /tmp/requirements.txt

# Create a separate virtual environment for the ETL scripts and dbt,
# so their libraries never conflict with Airflow's own libraries
RUN python -m venv /home/airflow/project_venv && \
    /home/airflow/project_venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt