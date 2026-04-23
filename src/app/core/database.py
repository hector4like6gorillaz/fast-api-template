import os
import asyncio
from typing import AsyncGenerator, Optional, Any

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy import text

from google.cloud.sql.connector import Connector

from app.core.settings import get_settings
from app.utils.logger import get_logger
from app.db.base import Base


logger = get_logger()
settings = get_settings()

engine = None
SessionLocal = None
connector: Optional[Connector] = None


# =========================================================
# 🔌 CLOUD SQL CONNECTION
# =========================================================
async def _get_cloud_connection() -> Any:
    global connector

    loop = asyncio.get_running_loop()

    if connector is None:
        logger.info("🔌 Initializing Cloud SQL Connector...")
        try:
            connector = Connector(loop=loop)
        except TypeError:
            connector = Connector()

    return await connector.connect_async(
        settings.CLOUDSQL_INSTANCE_CONNECTION_NAME,
        "asyncpg",
        user=settings.CLOUDSQL_DB_USER,
        password=settings.CLOUDSQL_DB_PASS.get_secret_value(),
        db=settings.CLOUDSQL_DB_NAME,
    )


# =========================================================
# 🔍 VALIDACIONES
# =========================================================
def _validate_cloud_config():
    required = {
        "CLOUDSQL_INSTANCE_CONNECTION_NAME": settings.CLOUDSQL_INSTANCE_CONNECTION_NAME,
        "CLOUDSQL_DB_USER": settings.CLOUDSQL_DB_USER,
        "CLOUDSQL_DB_PASS": settings.CLOUDSQL_DB_PASS,
        "CLOUDSQL_DB_NAME": settings.CLOUDSQL_DB_NAME,
    }

    missing = [k for k, v in required.items() if not v]

    if missing:
        logger.warning(f"⚠️ Missing CloudSQL vars: {missing}")
        return False

    return True


def _credentials_exist():
    path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if not path:
        logger.warning("⚠️ GOOGLE_APPLICATION_CREDENTIALS not set")
        return False

    if not os.path.exists(path):
        logger.warning(f"⚠️ Credentials file not found at: {path}")
        return False

    logger.info(f"🔑 Using GCP credentials at: {path}")
    return True


# =========================================================
# 🚀 INIT DB
# =========================================================
async def init_db():
    global engine, SessionLocal

    logger.info("🧠 DB Strategy: LOCAL → CLOUD → NONE")

    # ===============================
    # 🟢 LOCAL
    # ===============================
    if settings.DATABASE_URL:
        logger.info("🟢 Using LOCAL PostgreSQL")

        engine = create_async_engine(
            settings.DATABASE_URL,
            echo=False,
            pool_pre_ping=True,
        )

    # ===============================
    # ☁️ CLOUD
    # ===============================
    else:
        logger.info("🔎 No DATABASE_URL (Local) → trying CloudSQL...")

        if not _validate_cloud_config():
            logger.warning("❌ CloudSQL config incomplete")
            return

        if not _credentials_exist():
            logger.warning("❌ Skipping CloudSQL (no credentials)")
            return

        logger.info("☁️ Using CLOUD SQL (GCP)")

        engine = create_async_engine(
            "postgresql+asyncpg://",
            async_creator=_get_cloud_connection,
            echo=False,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
        )

    # ===============================
    # 🔗 SESSION
    # ===============================
    SessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    # ===============================
    # 🧪 TEST REAL
    # ===============================
    try:
        logger.info("🧪 Testing database connection...")

        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

        logger.info("✅ Database connection OK")

        # =========================================================
        # 🏗️ ENSURE SCHEMA + TABLES (DEV ONLY)
        # =========================================================
        await ensure_schema_and_tables()

    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        engine = None
        SessionLocal = None


# =========================================================
# 📦 DEPENDENCY
# =========================================================
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    if not SessionLocal:
        raise RuntimeError("Database not initialized")

    async with SessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"DB session error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


# =========================================================
# 🏗️ ENSURE SCHEMA + TABLES
# =========================================================
async def ensure_schema_and_tables():
    """
    Ensures schema and tables exist.

    ✔ Creates schema if not exists
    ✔ Creates tables from SQLAlchemy models

    ⚠️ Controlled by:
        - ENVIRONMENT_NAME
        - AUTO_CREATE_DB

    ⚠️ Intended ONLY for local/dev environments
    """

    # =========================================================
    # 🌍 ENV VALIDATION
    # =========================================================
    ALLOWED_ENVS = ["dev", "local", "localdev", "development"]

    env = settings.ENVIRONMENT_NAME.lower()
    auto_create = getattr(settings, "AUTO_CREATE_DB", False)

    if env not in ALLOWED_ENVS:
        logger.info("⏭️ Skipping schema/table creation (non-dev environment)")
        return

    if not auto_create:
        logger.info("⏭️ AUTO_CREATE_DB disabled → skipping schema/table creation")
        return

    # =========================================================
    # 🔌 ENGINE VALIDATION
    # =========================================================
    if not engine:
        logger.warning("⚠️ Engine not initialized, skipping schema creation")
        return

    # =========================================================
    # 🧱 SCHEMA VALIDATION
    # =========================================================
    schema = settings.DATABASE_SCHEMA

    if not schema:
        logger.warning("⚠️ DATABASE_SCHEMA is not defined → using default 'public'")
        schema = "public"

    try:
        logger.info(f"🏗️ Ensuring schema '{schema}' exists...")
        logger.info(f"⚙️ AUTO_CREATE_DB: {auto_create} | ENV: {env}")

        async with engine.begin() as conn:
            # =========================================================
            # 🧱 CREATE SCHEMA
            # =========================================================
            await conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))

            # =========================================================
            # 📦 CREATE TABLES
            # =========================================================
            await conn.run_sync(Base.metadata.create_all)

        logger.info(f"✅ Schema '{schema}' & tables ready")

    except Exception as e:
        logger.error(f"❌ Error ensuring schema/tables: {e}")
        raise
