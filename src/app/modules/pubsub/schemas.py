from pydantic import BaseModel
from typing import Optional, Dict, Any


class CreateTopicRequest(BaseModel):
    topic_id: str


class CreateSubscriptionRequest(BaseModel):
    subscription_id: str
    topic_id: str
    push_endpoint: Optional[str] = None


class PublishMessageRequest(BaseModel):
    topic_id: str
    payload: Dict[str, Any]