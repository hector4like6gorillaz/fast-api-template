import json
import asyncio
from typing import Optional, Dict, Any, List

from google.cloud import pubsub_v1
from google.api_core.exceptions import AlreadyExists, NotFound

from app.core.settings import Settings
from app.utils.logger import get_logger

logger = get_logger()


class PubSubService:
    def __init__(self, settings: Settings):
        self.settings = settings

        self.publisher: Optional[pubsub_v1.PublisherClient] = None
        self.subscriber: Optional[pubsub_v1.SubscriberClient] = None

        self.project_id: Optional[str] = settings.GCP_PROJECT_ID
        self.emulator_host: Optional[str] = settings.PUBSUB_EMULATOR_HOST

    # =========================================================
    # 🚀 START
    # =========================================================
    async def start(self):
        try:
            logger.info("📡 Initializing Pub/Sub...")

            if self.emulator_host:
                logger.info(f"🧪 Using Pub/Sub emulator: {self.emulator_host}")

                self.publisher = pubsub_v1.PublisherClient(
                    client_options={"api_endpoint": self.emulator_host}
                )

                self.subscriber = pubsub_v1.SubscriberClient(
                    client_options={"api_endpoint": self.emulator_host}
                )
            else:
                logger.info("🌍 Using real GCP Pub/Sub")

                self.publisher = pubsub_v1.PublisherClient()
                self.subscriber = pubsub_v1.SubscriberClient()

            logger.info("✅ Pub/Sub ready")

        except Exception as e:
            logger.error(f"❌ Pub/Sub init failed: {e}")
            raise

    # =========================================================
    # 🔍 TOPIC EXISTS
    # =========================================================
    async def topic_exists(self, topic_id: str) -> bool:
        if not self.publisher:
            return False

        topic_path = self.publisher.topic_path(self.project_id, topic_id)

        try:
            await asyncio.to_thread(
                self.publisher.get_topic,
                request={"topic": topic_path},
            )
            return True

        except NotFound:
            return False

        except Exception as e:
            logger.error(f"❌ Error checking topic: {e}")
            return False

    # =========================================================
    # 🔍 SUBSCRIPTION EXISTS
    # =========================================================
    async def subscription_exists(self, subscription_id: str) -> bool:
        if not self.subscriber:
            return False

        sub_path = self.subscriber.subscription_path(self.project_id, subscription_id)

        try:
            await asyncio.to_thread(
                self.subscriber.get_subscription,
                request={"subscription": sub_path},
            )
            return True

        except NotFound:
            return False

        except Exception as e:
            logger.error(f"❌ Error checking subscription: {e}")
            return False

    # =========================================================
    # 📤 PUBLISH (STRICT)
    # =========================================================
    async def publish(
        self,
        topic_id: str,
        message: Dict[str, Any],
    ) -> str:
        if not self.publisher:
            logger.warning("⚠️ Pub/Sub not available")
            raise Exception("Pub/Sub not initialized")

        topic_path = self.publisher.topic_path(self.project_id, topic_id)

        # 🔥 VALIDACIÓN FUERTE
        exists = await self.topic_exists(topic_id)

        if not exists:
            logger.error(f"❌ Topic '{topic_id}' not found")
            raise NotFound(f"Topic '{topic_id}' not found")

        try:
            payload = json.dumps(message).encode("utf-8")

            future = self.publisher.publish(topic_path, payload)

            message_id = await asyncio.to_thread(future.result)

            logger.info(f"📤 Message published to {topic_id}")
            return message_id

        except Exception as e:
            logger.error(f"❌ Publish failed: {e}")
            raise

    # =========================================================
    # 🧱 CREATE TOPIC (solo manual)
    # =========================================================
    async def create_topic(self, topic_id: str):
        topic_path = self.publisher.topic_path(self.project_id, topic_id)

        try:
            await asyncio.to_thread(
                self.publisher.create_topic,
                name=topic_path,
            )
            return {"created": True, "topic_id": topic_id}

        except AlreadyExists:
            return {"created": False, "topic_id": topic_id}

    # =========================================================
    # 🧱 CREATE SUBSCRIPTION (solo manual)
    # =========================================================
    async def create_subscription(
        self,
        subscription_id: str,
        topic_id: str,
        push_endpoint: str | None = None,
    ):
        topic_path = self.publisher.topic_path(self.project_id, topic_id)

        subscription_path = self.subscriber.subscription_path(
            self.project_id, subscription_id
        )

        try:
            push_config = None

            if push_endpoint:
                push_config = pubsub_v1.types.PushConfig(push_endpoint=push_endpoint)

            await asyncio.to_thread(
                self.subscriber.create_subscription,
                name=subscription_path,
                topic=topic_path,
                push_config=push_config,
            )

            return {"created": True, "subscription_id": subscription_id}

        except AlreadyExists:
            return {"created": False, "subscription_id": subscription_id}

    # =========================================================
    # 📚 LIST TOPICS
    # =========================================================
    async def list_topics(self) -> List[str]:
        if not self.publisher:
            logger.warning("⚠️ Publisher not initialized")
            return []

        project = f"projects/{self.project_id}"
        topics = []

        try:
            response = await asyncio.to_thread(
                self.publisher.list_topics,
                request={"project": project},
            )

            for topic in response:
                topics.append(topic.name)

            return topics

        except Exception as e:
            logger.error(f"❌ Error listing topics: {e}")
            return []

    # =========================================================
    # 📚 LIST SUBSCRIPTIONS
    # =========================================================
    async def list_subscriptions(self) -> List[str]:
        if not self.subscriber:
            logger.warning("⚠️ Subscriber not initialized")
            return []

        project = f"projects/{self.project_id}"
        subs = []

        try:
            response = await asyncio.to_thread(
                self.subscriber.list_subscriptions,
                request={"project": project},
            )

            for sub in response:
                subs.append(sub.name)

            return subs

        except Exception as e:
            logger.error(f"❌ Error listing subscriptions: {e}")
            return []
