from typing import Optional
from google.genai import Client
from google.auth import exceptions as auth_exceptions

from app.core.settings import Settings
from app.utils.logger import get_logger


logger = get_logger()


class GeminiService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client: Optional[Client] = None

    # =========================================================
    # 🔍 VALIDACIÓN
    # =========================================================
    def _validate_config(self):
        required = {
            "GCP_PROJECT_ID": self.settings.GCP_PROJECT_ID,
            "GCP_LOCATION": self.settings.GCP_LOCATION,
        }

        missing = [k for k, v in required.items() if not v]

        if missing:
            logger.warning(f"⚠️ Gemini missing config: {missing}")
            return False

        return True

    # =========================================================
    # 🚀 START
    # =========================================================
    async def start(self):
        logger.info("🤖 Initializing Gemini Service...")

        if not self._validate_config():
            raise Exception("Gemini config incomplete")

        try:
            self.client = Client(
                vertexai=True,
                project=self.settings.GCP_PROJECT_ID,
                location=self.settings.GCP_LOCATION,
            ).aio

            logger.info(
                f"✅ Gemini ready (project={self.settings.GCP_PROJECT_ID}, location={self.settings.GCP_LOCATION})"
            )

        except auth_exceptions.GoogleAuthError as e:
            logger.error(f"❌ Gemini auth failed: {e}")
            raise Exception("Gemini auth failed")

        except Exception as e:
            logger.error(f"❌ Gemini init error: {e}")
            raise

    # =========================================================
    # 🧪 HEALTH CHECK
    # =========================================================
    async def check(self):
        if not self.client:
            return False

        try:
            logger.info("🧪 Testing Gemini connection...")

            models = await self.client.models.list()

            if not models:
                raise Exception("No models available")

            logger.info("✅ Gemini connection OK")
            return True

        except Exception as e:
            logger.warning(f"⚠️ Gemini degraded: {e}")
            return False

    # =========================================================
    # 🔻 SHUTDOWN
    # =========================================================
    async def shutdown(self):
        if self.client:
            await self.client.aclose()
            logger.info("🔻 Gemini stopped")
