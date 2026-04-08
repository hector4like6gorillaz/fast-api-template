import asyncio
import json

from google.cloud import pubsub_v1
from app.core.settings import get_settings
from app.utils.logger import get_logger

from app.jobs.extractor_job import extractor_job

logger = get_logger()
settings = get_settings()


class ExtractorWorker:
    def __init__(self):
        self.project_id = settings.GCP_PROJECT_ID
        self.subscription_id = settings.EXTRACCION_SUBSCRIPTION_ID

        if settings.PUBSUB_EMULATOR_HOST:
            self.subscriber = pubsub_v1.SubscriberClient(
                client_options={"api_endpoint": settings.PUBSUB_EMULATOR_HOST}
            )
        else:
            self.subscriber = pubsub_v1.SubscriberClient()

        self.subscription_path = self.subscriber.subscription_path(
            self.project_id,
            self.subscription_id,
        )

    async def process_message(self, data: dict):
        await extractor_job(data)

    async def listen(self):
        while True:
            response = await asyncio.to_thread(
                self.subscriber.pull,
                request={
                    "subscription": self.subscription_path,
                    "max_messages": 1,
                },
                timeout=5.0,
            )

            for msg in response.received_messages:
                try:
                    data = json.loads(msg.message.data.decode())

                    await self.process_message(data)

                    await asyncio.to_thread(
                        self.subscriber.acknowledge,
                        request={
                            "subscription": self.subscription_path,
                            "ack_ids": [msg.ack_id],
                        },
                    )

                except Exception as e:
                    logger.error(f"Error: {e}")
