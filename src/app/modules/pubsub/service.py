from typing import Any, Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import Settings
from app.integrations.pubsub import PubSubService
from app.modules.pubsub.model import WorkerJob
from app.shared.pagination.pagination import paginate
from app.modules.pubsub.schemas import WorkerJobResponse
from app.shared.pagination.user_schemas import PaginationParams


class PubSubModuleService:
    def __init__(self, pubsub: PubSubService, settings: Optional[Settings] = None):
        self.pubsub = pubsub
        self.settings = settings

    # ==============================
    # PUBSUB
    # ==============================
    async def create_topic(self, topic_id: str):
        return await self.pubsub.create_topic(topic_id)

    async def create_subscription(
        self,
        subscription_id: str,
        topic_id: str,
        push_endpoint: str | None = None,
    ):
        return await self.pubsub.create_subscription(
            subscription_id,
            topic_id,
            push_endpoint,
        )

    async def publish(self, topic_id: str, payload: Dict[str, Any]):
        # Generic admin passthrough (POST /api/v1/pubsub/publish): the payload is
        # an arbitrary JSON object by design, not the example-flow contract.
        message_id = await self.pubsub.publish(topic_id, payload)

        return {
            "message_id": message_id,
            "topic_id": topic_id,
        }

    async def list_topics(self):
        return await self.pubsub.list_topics()

    async def list_subscriptions(self):
        return await self.pubsub.list_subscriptions()

    # ==============================
    # WORKER JOBS (PAGINADO)
    # ==============================
    async def get_worker_jobs(
        self, db: AsyncSession, pagination: PaginationParams, base_url: str = ""
    ):
        query = select(WorkerJob).order_by(WorkerJob.created_at.desc())

        return await paginate(
            query=query,
            session=db,
            pagination=pagination,
            base_url=base_url,
            response_schema=WorkerJobResponse,
        )

    async def setup_dev_resources(self):

        resources = [
            {
                "topic": self.settings.EXAMPLE_TOPIC_ID,
                "subscription": self.settings.EXAMPLE_SUBSCRIPTION_ID,
            },
            # agrega más conforme crecen
            # {
            #     "topic": self.settings.WORKER_TOPIC_3,
            #     "subscription": self.settings.WORKER_SUBSCRIPTION_3,
            # },
        ]

        results = []

        for item in resources:
            topic_id = item["topic"]
            subscription_id = item["subscription"]

            topic_result = await self.pubsub.create_topic(topic_id)

            sub_result = await self.pubsub.create_subscription(
                subscription_id,
                topic_id,
            )

            results.append(
                {
                    "topic": topic_result,
                    "subscription": sub_result,
                }
            )

        return results
