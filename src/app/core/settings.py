from functools import lru_cache
from typing import Optional
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # =========================================================
    # 🔧 CORE
    # =========================================================
    PROJECT_NAME: str = "fastapi-template"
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
    GOOGLE_CLOUD_PROJECT: Optional[str] = None
    GCP_LOCATION: Optional[str] = None
    CLOUDSTORAGE_ID: Optional[str] = None

    # =========================================================
    # 📩 PUBSUB
    # =========================================================
    PUBSUB_EMULATOR_HOST: Optional[str] = None

    # Example flow topic/subscription. Kept as first-class fields because the
    # current worker contract depends on these exact names.
    EXAMPLE_TOPIC_ID: Optional[str] = None
    EXAMPLE_SUBSCRIPTION_ID: Optional[str] = None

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
    # 🗄️ DATABASE LOCAL if exist
    # =========================================================
    DATABASE_URL: Optional[str] = None
    AUTO_CREATE_DB: bool = False

    # =========================================================
    # 🗄️ DATABASE
    # =========================================================
    DATABASE_SCHEMA: Optional[str] = None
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
    JWT_ALGORITHM: Optional[str] = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: Optional[int] = 1440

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
    # When the app runs under Docker/compose the real values are injected as
    # process environment variables (compose `env_file:`), so these files are
    # only a convenience for running the app directly from the repo root.
    # Missing files are ignored by pydantic-settings.
    model_config = SettingsConfigDict(
        env_file=("config/.env.localdev", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # =========================================================
    # 🔥 SOFT VALIDATION (never blocks startup)
    # =========================================================
    def log_missing(self, logger) -> None:
        """
        Logs a summary of optional integrations that are not configured.

        In local development these are expected to be empty: they are reported
        at INFO level and never block startup (integrations degrade gracefully).
        Only in a non-local environment does a missing security-critical value
        escalate to WARNING.
        """
        logger.info(
            "🗄️  DATABASE_URL: "
            + ("set" if self.DATABASE_URL else "unset (will try Cloud SQL)")
        )
        logger.info(f"🌍 ENVIRONMENT_NAME: {self.ENVIRONMENT_NAME}")

        optional_integrations = {
            "Vertex/Gemini (GCP_PROJECT_ID)": self.GCP_PROJECT_ID,
            "Vertex/Gemini (GCP_LOCATION)": self.GCP_LOCATION,
            "Cloud SQL (CLOUDSQL_DB_NAME)": self.CLOUDSQL_DB_NAME,
            "Auth JWT (JWT_SECRET_KEY)": self.JWT_SECRET_KEY,
            "Azure AD (AZURE_CLIENT_ID)": self.AZURE_CLIENT_ID,
            "Email (EMAIL + SMTP_PASSWORD)": bool(self.EMAIL and self.SMTP_PASSWORD),
        }
        not_configured = [name for name, value in optional_integrations.items() if not value]

        if not_configured:
            logger.info(
                "ℹ️  Optional integrations not configured "
                "(safe to ignore in local dev): " + ", ".join(not_configured)
            )
        else:
            logger.info("✅ All optional integrations configured")

        local_envs = {"LOCALDEV", "LOCAL", "DEV", "DEVELOPMENT", "TEST"}
        if self.ENVIRONMENT_NAME.upper() not in local_envs and not self.JWT_SECRET_KEY:
            logger.warning(
                "⚠️ JWT_SECRET_KEY is not set in a non-local environment "
                f"({self.ENVIRONMENT_NAME})"
            )


# =========================================================
# 🧠 SINGLETON
# =========================================================
@lru_cache()
def get_settings() -> Settings:
    return Settings()
