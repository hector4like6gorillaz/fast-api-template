from functools import lru_cache
from typing import Optional
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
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
    # ☁️ GCP
    # =========================================================
    GCP_PROJECT_ID: Optional[str] = None
    GCP_LOCATION: Optional[str] = None

    # =========================================================
    # 📩 PUBSUB
    # =========================================================
    EXTRACCION_TOPIC_ID: Optional[str] = None
    EXTRACCION_SUBSCRIPTION_ID: Optional[str] = None

    # =========================================================
    # 🪣 STORAGE
    # =========================================================
    CLOUDSTORAGE_ID: Optional[str] = None

    # =========================================================
    # 🗄️ DATABASE LOCAL if exist
    # =========================================================
    DATABASE_URL: Optional[str] = None

    # =========================================================
    # 🗄️ DATABASE
    # =========================================================
    CLOUDSQL_ID: Optional[str] = None
    CLOUDSQL_DB_NAME: Optional[str] = None
    CLOUDSQL_DB_SCHEMA: Optional[str] = None
    CLOUDSQL_DB_USER: Optional[str] = None
    CLOUDSQL_DB_PASS: Optional[SecretStr] = None
    CLOUDSQL_DB_HOST: Optional[str] = None
    CLOUDSQL_DB_PORT: Optional[str] = None
    CLOUDSQL_INSTANCE_CONNECTION_NAME: Optional[str] = None

    # =========================================================
    # 🔐 SECURITY
    # =========================================================
    JWT_SECRET_KEY: Optional[SecretStr] = None
    JWT_ALGORITHM: Optional[str] = None

    # =========================================================
    # 🔑 AZURE
    # =========================================================
    AZURE_CLIENT_ID: Optional[str] = None
    AZURE_JWKS_URL: Optional[str] = None
    AZURE_JWKS_KEYS_URL: Optional[str] = None

    # =========================================================
    # ✉️ EMAIL
    # =========================================================
    SMTP_PASSWORD: Optional[SecretStr] = None
    EMAIL: Optional[str] = None  # tu Gmail o cualquier remitente

    # =========================================================
    # ⚙️ CONFIG
    # =========================================================
    model_config = SettingsConfigDict(
        env_file="/app/.env",
        extra="ignore",
    )

    # =========================================================
    # 🔥 VALIDACIONES SUAVES (NO ROMPEN)
    # =========================================================
    def log_missing(self, logger):
        missing = []

        logger.info(f"DATABASE_URL: {self.DATABASE_URL}")

        if not self.GCP_PROJECT_ID:
            missing.append("GCP_PROJECT_ID")

        if not self.CLOUDSQL_DB_NAME:
            missing.append("CLOUDSQL_DB_NAME")

        if not self.JWT_SECRET_KEY:
            missing.append("JWT_SECRET_KEY")

        # --- Email check ---
        if not self.SMTP_PASSWORD or not self.EMAIL:
            missing.append("SMTP_PASSWORD / EMAIL")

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