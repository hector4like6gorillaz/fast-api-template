import json
import asyncio
from typing import Optional, Dict, Any

from google.cloud import pubsub_v1

from app.utils.logger import get_logger


logger = get_logger()


class PubSubService:
    def __init__(self, settings):
        self.settings = settings
        self.publisher: Optional[pubsub_v1.PublisherClient] = None

    # =========================================================
    # 🚀 START
    # =========================================================
    async def start(self):
        missing = []

        if not self.settings.GCP_PROJECT_ID:
            missing.append("GCP_PROJECT_ID")

        if missing:
            raise Exception(f"Missing PubSub config: {missing}")

        try:
            logger.info("📡 Initializing PubSub client...")
            self.publisher = pubsub_v1.PublisherClient()
            logger.info("✅ PubSub ready")

        except Exception as e:
            logger.error(f"❌ PubSub init failed: {e}")
            raise

    # =========================================================
    # 🧪 HEALTH CHECK
    # =========================================================
    async def check(self):
        if not self.publisher:
            logger.warning("⚠️ PubSub not initialized")
            return False

        logger.info("🧪 PubSub check OK")
        return True

    # =========================================================
    # 🛑 SHUTDOWN
    # =========================================================
    async def shutdown(self):
        logger.info("🛑 Closing PubSub...")

        if self.publisher and hasattr(self.publisher, "transport"):
            try:
                self.publisher.transport.close()
                logger.info("✅ PubSub closed")
            except Exception as e:
                logger.error(f"❌ Error closing PubSub: {e}")

        self.publisher = None

    # =========================================================
    # 📤 PUBLISH (LO IMPORTANTE)
    # =========================================================
    async def publish(
        self,
        topic_id: str,
        message: Dict[str, Any],
    ) -> Optional[str]:
        if not self.publisher:
            logger.warning("⚠️ PubSub not available")
            return None

        try:
            project_id = self.settings.GCP_PROJECT_ID
            topic_path = self.publisher.topic_path(project_id, topic_id)

            payload = json.dumps(message).encode("utf-8")

            future = self.publisher.publish(topic_path, data=payload)

            message_id = await asyncio.to_thread(future.result)

            logger.info(f"📤 Message published: {message_id}")
            return message_id

        except Exception as e:
            logger.error(f"❌ Publish failed: {e}")
            return None
