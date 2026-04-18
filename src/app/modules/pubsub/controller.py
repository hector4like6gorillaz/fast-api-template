from fastapi import APIRouter, Request

from app.modules.pubsub.schemas import (
    CreateTopicRequest,
    CreateSubscriptionRequest,
    PublishMessageRequest,
)
from app.modules.pubsub.service import PubSubModuleService
from app.shared.schemas.standard_response import StandardResponse

router = APIRouter(prefix="/pubsub", tags=["PubSub"])


# ==============================
# CREATE TOPIC
# ==============================
@router.post("/topic", response_model=StandardResponse[dict])
async def create_topic(request: Request, payload: CreateTopicRequest):
    service = PubSubModuleService(request)

    data = await service.create_topic(payload.topic_id)

    return StandardResponse(
        code=200,
        success=True,
        message="Topic processed",
        data=data,
    )


# ==============================
# CREATE SUBSCRIPTION
# ==============================
@router.post("/subscription", response_model=StandardResponse[dict])
async def create_subscription(
    request: Request,
    payload: CreateSubscriptionRequest,
):
    service = PubSubModuleService(request)

    data = await service.create_subscription(
        payload.subscription_id,
        payload.topic_id,
        payload.push_endpoint,
    )

    return StandardResponse(
        code=200,
        success=True,
        message="Subscription processed",
        data=data,
    )


# ==============================
# PUBLISH TEST
# ==============================
@router.post("/publish", response_model=StandardResponse[dict])
async def publish_message(
    request: Request,
    payload: PublishMessageRequest,
):
    service = PubSubModuleService(request)

    data = await service.publish(
        payload.topic_id,
        payload.payload,
    )

    return StandardResponse(
        code=200,
        success=True,
        message="Message published",
        data=data,
    )


@router.get("/topics")
async def get_topics(request: Request):
    pubsub = request.app.state.services["pubsub"]

    topics = await pubsub.list_topics()

    return StandardResponse(
        code=200,
        success=True,
        data=topics,
        message="Topics list",
    )


@router.get("/subscriptions")
async def get_subscriptions(request: Request):
    pubsub = request.app.state.services["pubsub"]

    subs = await pubsub.list_subscriptions()

    return StandardResponse(
        code=200,
        success=True,
        data=subs,
        message="Subscriptions list",
    )
