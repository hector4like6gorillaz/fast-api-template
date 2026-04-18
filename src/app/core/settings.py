from functools import lru_cache
from typing import Optional
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # =========================================================
    # 🌐 PROJECT NAME
    # =========================================================
    PROJECT_NAME: str = "poc-realidad-alterada"

    # =========================================================
    # 🔧 CORE
    # =========================================================
    ENVIRONMENT_NAME: str = "LOCALDEV"
    LOG_LEVEL: str = "DEBUG"
    DANGER_MODE: bool = True

    # =========================================================
    # 🌐 CORS
    # =========================================================
    CORS_ALLOWED_ORIGINS: str = "*"

    # =========================================================
    # 🪣 STORAGE / MINIO
    # =========================================================
    STORAGE_PROVIDER: Optional[str] = None
    STORAGE_BUCKET: Optional[str] = None

    MINIO_ENDPOINT: Optional[str] = None
    MINIO_ACCESS_KEY: Optional[str] = None
    MINIO_SECRET_KEY: Optional[str] = None
    MINIO_SECURE: bool = False

    # =========================================================
    # 📬 PUB/SUB (EMULATOR / GCP)
    # =========================================================
    GCP_PROJECT_ID: Optional[str] = None
    GCP_LOCATION: Optional[str] = None

    IMAGES_TOPIC_ID: Optional[str] = None
    IMAGES_SUBSCRIPTION_ID: Optional[str] = None

    EXAMPLE_TOPIC_ID: Optional[str] = None
    EXAMPLE_SUBSCRIPTION_ID: Optional[str] = None

    PUBSUB_EMULATOR_HOST: Optional[str] = None

    # =========================================================
    # 🗄️ DATABASE LOCAL
    # =========================================================
    DATABASE_URL: Optional[str] = None

    # =========================================================
    # 🔐 SECURITY
    # =========================================================
    JWT_SECRET_KEY: Optional[SecretStr] = None
    JWT_ALGORITHM: Optional[str] = None

    # =========================================================
    # ✉️ EMAIL
    # =========================================================
    SMTP_PASSWORD: Optional[SecretStr] = None
    EMAIL: Optional[str] = None

    # =========================================================
    # ⚙️ CONFIG
    # =========================================================
    model_config = SettingsConfigDict(
        env_file="/app/.env",
        extra="ignore",
    )

    # =========================================================
    # 🔥 VALIDACIONES SUAVES
    # =========================================================
    def log_missing(self, logger):
        missing = []

        logger.info(f"DATABASE_URL: {self.DATABASE_URL}")
        logger.info(f"PUBSUB_EMULATOR_HOST: {self.PUBSUB_EMULATOR_HOST}")

        if not self.DATABASE_URL:
            missing.append("DATABASE_URL")

        if not self.GCP_PROJECT_ID:
            missing.append("GCP_PROJECT_ID")

        if not self.IMAGES_TOPIC_ID:
            missing.append("IMAGES_TOPIC_ID")

        if not self.IMAGES_SUBSCRIPTION_ID:
            missing.append("IMAGES_SUBSCRIPTION_ID")

        if not self.EXAMPLE_TOPIC_ID:
            missing.append("EXAMPLE_TOPIC_ID")

        if not self.EXAMPLE_SUBSCRIPTION_ID:
            missing.append("EXAMPLE_SUBSCRIPTION_ID")

        if missing:
            logger.warning(f"⚠️ Missing env vars: {', '.join(missing)}")
        else:
            logger.info("✅ All critical env vars present")


# =========================================================
# 🧠 SINGLETON
# =========================================================
@lru_cache()
def get_settings() -> Settings:
    return Settings()
