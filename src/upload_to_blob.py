"""Upload the processed BCE CSV files to Azure Blob Storage."""

import os 
from pathlib import Path

from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CONTAINER_NAME = "bce-processed"

def upload_processed_files():
    load_dotenv(ENV_FILE)
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    if not connection_string:
        raise ValueError("AZURE_STORAGE_CONNECTION_STRING is missing from .env")

    service_client = BlobServiceClient.from_connection_string(connection_string)
    container_client = service_client.get_container_client(CONTAINER_NAME)

    csv_files = sorted(PROCESSED_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f" No CSV file found in {PROCESSED_DIR}")

    for file_path in csv_files:
        size_mb = file_path.stat().st_size / (1024 * 1024)
        print(f"Uploading {file_path.name} ({size_mb:.1f} MB)...")
        with open(file_path, "rb") as data:
            container_client.upload_blob(name=file_path.name, data=data, overwrite=True)
    print(f"Done: {len(csv_files)} files(s) uploaded to container '{CONTAINER_NAME}'.")

if __name__ == "__main__":
    upload_processed_files()