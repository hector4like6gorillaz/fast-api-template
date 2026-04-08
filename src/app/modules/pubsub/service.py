from fastapi import Request


class PubSubModuleService:
    def __init__(self, request: Request):
        self.pubsub = request.app.state.services["pubsub"]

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

    async def publish(self, topic_id: str, payload: dict):
        message_id = await self.pubsub.publish(topic_id, payload)

        return {
            "message_id": message_id,
            "topic_id": topic_id,
        }

    async def list_topics(self):
        return await self.pubsub.list_topics()

    async def list_subscriptions(self):
        return await self.pubsub.list_subscriptions()
