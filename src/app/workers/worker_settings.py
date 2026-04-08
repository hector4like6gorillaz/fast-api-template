# src/app/workers/worker_settings.py
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env.localdev")


class WorkerSettings:
    # --- Project ---
    PROJECT_NAME = os.getenv("PROJECT_NAME", "poc-realidad-alterada")
    ENVIRONMENT_NAME = os.getenv("ENVIRONMENT_NAME", "LOCALDEV")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")

    # --- Storage ---
    STORAGE_PROVIDER = os.getenv("STORAGE_PROVIDER", "minio")
    STORAGE_BUCKET = os.getenv("STORAGE_BUCKET", "dev-realidad-alterada")
    MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
    MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "admin")
    MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "password123")
    MINIO_SECURE = os.getenv("MINIO_SECURE", "false") == "true"

    # --- Pub/Sub ---
    PUBSUB_EMULATOR_HOST = os.getenv("PUBSUB_EMULATOR_HOST")
    GCP_PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
    IMAGES_SUBSCRIPTION_ID = os.getenv("IMAGES_SUBSCRIPTION_ID", "images-sub")
    IMAGES_TOPIC_ID = os.getenv("IMAGES_TOPIC_ID", "images-topic")
