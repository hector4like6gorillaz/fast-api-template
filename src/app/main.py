from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.settings import get_settings
from app.utils.logger import get_logger
from app.core.database import init_db

from app.integrations.gemini import GeminiService
from app.integrations.pubsub import PubSubService
from app.integrations.storage import StorageService


from app.api.router import router
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.websocket.routes import router as ws_router

from app.shared.handlers.exceptions_handlers import (
    request_validation_exception_handler,
    api_exception_handler,
    http_exception_handler,
    generic_exception_handler,
)
from app.shared.exceptions import APIException


logger = get_logger()
settings = get_settings()
settings.log_missing(logger)


# =========================================================
# 🔁 LIFESPAN
# =========================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting API Template...")
    logger.info(f"Environment: {settings.ENVIRONMENT_NAME}")
    logger.info(f"📦 DB Schema: {settings.DATABASE_SCHEMA}")
    logger.info(f"⚙️ Auto create DB: {settings.AUTO_CREATE_DB}")

    # 🔥 INIT DB
    try:
        await init_db()
    except Exception as e:
        logger.warning(f"⚠️ DB init failed: {e}")

    app.state.services = {}

    services = {
        "gemini": GeminiService,
        "pubsub": PubSubService,
        "storage": StorageService,
    }

    for name, ServiceClass in services.items():
        try:
            service = ServiceClass(settings)
            await service.start()

            if hasattr(service, "check"):
                ok = await service.check()
                if not ok:
                    raise Exception("Healthcheck failed")

            app.state.services[name] = service
            logger.info(f"✅ {name.upper()} ready")

        except Exception as e:
            app.state.services[name] = None
            logger.warning(f"⚠️ {name.upper()} not available -> {e}")

    logger.info("🔥 API ready to work ᓚ₍⑅^..^₎♡")

    yield

    logger.info("🛑 Shutting down...")

    for name, service in app.state.services.items():
        if service and hasattr(service, "shutdown"):
            try:
                await service.shutdown()
                logger.info(f"🔻 {name.upper()} stopped")
            except Exception as e:
                logger.error(f"❌ Error shutting down {name}: {e}")


# =========================================================
# 🚀 APP
# =========================================================
app = FastAPI(
    title="Backend Template Pro",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.logger = logger
app.state.settings = settings

app.add_exception_handler(RequestValidationError, request_validation_exception_handler)
app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)


# CORS_ALLOWED_ORIGINS is a comma-separated list ("*" allows any origin).
# Browsers reject wildcard origin together with credentials, so credentials are
# only enabled when an explicit origin list is provided.
_cors_origins = [o.strip() for o in (settings.CORS_ALLOWED_ORIGINS or "").split(",") if o.strip()]
_cors_allow_all = _cors_origins == ["*"] or not _cors_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _cors_allow_all else _cors_origins,
    allow_credentials=not _cors_allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# 🔍 Include Routers
# =========================================================
app.include_router(router)  # backend
app.include_router(ws_router)  # websocket


# =========================================================
# 🔍 ENDPOINTS BASE
# =========================================================
@app.get("/")
def root():
    return {
        "message": "API Template funcionando",
        "env": settings.ENVIRONMENT_NAME,
    }


@app.get("/health")
def health():
    services_status = {}

    for name, service in app.state.services.items():
        services_status[name] = "ok" if service else "not_configured"

    return {
        "status": "ok",
        "services": services_status,
    }
