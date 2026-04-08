import asyncio
import json

from google.cloud import pubsub_v1
from google.api_core import exceptions

from app.core.settings import get_settings
from app.utils.logger import get_logger

# 👇 IMPORTANTE: usa el job correcto
from app.jobs.image_processing_job import process_images


logger = get_logger()
settings = get_settings()


class ImageProcessingWorker:
    def __init__(self):
        self.project_id = settings.GCP_PROJECT_ID
        self.subscription_id = settings.IMAGES_SUBSCRIPTION_ID

        # 🔥 EMULATOR o GCP REAL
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

        logger.info("🆕 Image Processing Worker initialized")
        logger.info(f"📡 PubSub endpoint: {settings.PUBSUB_EMULATOR_HOST}")
        logger.info(f"📡 Project: {self.project_id}")
        logger.info(f"📡 Subscription: {self.subscription_id}")

    # =========================================================
    # ⏳ WAIT FOR SUBSCRIPTION
    # =========================================================
    async def wait_for_subscription(self):
        logger.info("⏳ Waiting for IMAGES subscription to exist...")

        while True:
            try:
                await asyncio.to_thread(
                    self.subscriber.get_subscription,
                    request={"subscription": self.subscription_path},
                )

                logger.info(f"✅ Subscription ready: {self.subscription_id}")
                return

            except Exception:
                logger.warning("⏳ Subscription not ready, retrying in 2s...")
                await asyncio.sleep(2)

    # =========================================================
    # 🧠 PROCESS MESSAGE
    # =========================================================
    async def process_message(self, message_data: dict):
        logger.info(f"📩 [IMAGES] Message received: {message_data}")

        try:
            await process_images(message_data)
            logger.info("🆕 Image processing job executed successfully")

        except Exception as e:
            logger.error(f"❌ Error processing image job: {e}")
            raise

    # =========================================================
    # 🔁 LISTEN LOOP
    # =========================================================
    async def listen(self):
        logger.info(f"👂 Listening to IMAGES subscription: {self.subscription_id}")

        while True:
            try:
                response = await asyncio.to_thread(
                    self.subscriber.pull,
                    request={
                        "subscription": self.subscription_path,
                        "max_messages": 1,
                    },
                    timeout=5.0,
                )

                if not response.received_messages:
                    await asyncio.sleep(1)
                    continue

                for received_message in response.received_messages:
                    try:
                        data = json.loads(
                            received_message.message.data.decode("utf-8")
                        )

                        # 🔥 ejecutar job
                        await self.process_message(data)

                        # ✅ ACK solo si TODO salió bien
                        await asyncio.to_thread(
                            self.subscriber.acknowledge,
                            request={
                                "subscription": self.subscription_path,
                                "ack_ids": [received_message.ack_id],
                            },
                        )

                        logger.info("✅ Message acknowledged (IMAGES)")

                    except Exception as e:
                        logger.error(f"❌ Processing failed: {e}")
                        # ❌ NO ACK → reintento automático

            except (exceptions.DeadlineExceeded, TimeoutError):
                continue

            except Exception as e:
                logger.error(f"💥 Worker error: {e}")
                await asyncio.sleep(5)


# =========================================================
# 🚀 ENTRYPOINT
# =========================================================
async def main():
    logger.info("🚀 Starting Image Processing Worker...")

    worker = ImageProcessingWorker()

    # 🔥 orden correcto
    await worker.wait_for_subscription()
    await worker.listen()


if __name__ == "__main__":
    asyncio.run(main())