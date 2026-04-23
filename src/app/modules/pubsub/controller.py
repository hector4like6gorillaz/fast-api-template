from fastapi import APIRouter, Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.pubsub.schemas import (
    CreateTopicRequest,
    CreateSubscriptionRequest,
    PublishMessageRequest,
)

from app.modules.pubsub.service import PubSubModuleService
from app.shared.schemas.standard_response import StandardResponse
from app.shared.pagination.pagination import PaginatedResult
from app.shared.pagination.user_schemas import PaginationParams


router = APIRouter(prefix="/pubsub", tags=["PubSub"])


@router.post("/topic", response_model=StandardResponse[dict])
async def create_topic(request: Request, payload: CreateTopicRequest):
    """
    Crea un topic en Pub/Sub utilizando el identificador proporcionado.
    Si el topic ya existe, el servicio puede manejarlo de forma idempotente.
    """
    pubsub = request.app.state.services["pubsub"]
    service = PubSubModuleService(pubsub)

    data = await service.create_topic(payload.topic_id)

    return StandardResponse(
        code=200,
        success=True,
        message="Topic processed",
        data=data,
    )


@router.post("/subscription", response_model=StandardResponse[dict])
async def create_subscription(
    request: Request,
    payload: CreateSubscriptionRequest,
):
    """
    Crea una suscripción asociada a un topic existente en Pub/Sub.
    Permite configurar opcionalmente un endpoint para modo push.
    """
    pubsub = request.app.state.services["pubsub"]
    service = PubSubModuleService(pubsub)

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


@router.post("/publish", response_model=StandardResponse[dict])
async def publish_message(
    request: Request,
    payload: PublishMessageRequest,
):
    """
    Publica un mensaje en un topic de Pub/Sub.
    El payload enviado será distribuido a las suscripciones asociadas.
    """
    pubsub = request.app.state.services["pubsub"]
    service = PubSubModuleService(pubsub)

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


@router.get("/topics", response_model=StandardResponse[list])
async def get_topics(request: Request):
    """
    Obtiene la lista de topics disponibles en Pub/Sub.
    """
    pubsub = request.app.state.services["pubsub"]
    service = PubSubModuleService(pubsub)

    data = await service.list_topics()

    return StandardResponse(
        code=200,
        success=True,
        data=data,
        message="Topics list",
    )


@router.get("/subscriptions", response_model=StandardResponse[list])
async def get_subscriptions(request: Request):
    """
    Obtiene la lista de suscripciones registradas en Pub/Sub.
    """
    pubsub = request.app.state.services["pubsub"]
    service = PubSubModuleService(pubsub)

    data = await service.list_subscriptions()

    return StandardResponse(
        code=200,
        success=True,
        data=data,
        message="Subscriptions list",
    )


@router.get("/jobs", response_model=StandardResponse[PaginatedResult])
async def get_worker_jobs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
):
    """
    Recupera los jobs procesados por los workers de manera paginada.
    Incluye información de ejecución y estado almacenada en base de datos.
    """
    pubsub = request.app.state.services["pubsub"]
    service = PubSubModuleService(pubsub)

    data = await service.get_worker_jobs(
        db=db,
        pagination=pagination,
    )

    return StandardResponse(
        code=200,
        success=True,
        message="Worker jobs fetched",
        data=data,
    )


@router.post("/setup-dev", response_model=StandardResponse[list])
async def setup_dev(request: Request):
    """
    Crea automáticamente los topics y suscripciones necesarios
    para el entorno de desarrollo local, basándose en la configuración
    definida en settings.
    """
    pubsub = request.app.state.services["pubsub"]
    settings = request.app.state.settings

    service = PubSubModuleService(pubsub, settings)

    data = await service.setup_dev_resources()

    return StandardResponse(
        code=200,
        success=True,
        message="Dev resources created",
        data=data,
    )
