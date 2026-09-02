from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional, Any, Dict
from datetime import datetime
import uuid


class WorkerJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    job_type: str
    folder_id: Optional[str] = None
    status: str

    payload: Optional[Any] = None
    result: Optional[Any] = None
    error: Optional[str] = None

    created_at: datetime
    processed_at: Optional[datetime] = None

    # 🔥 FIX UUID → str
    @field_validator("id", mode="before")
    @classmethod
    def convert_uuid(cls, v):
        if isinstance(v, uuid.UUID):
            return str(v)
        return v


class CreateTopicRequest(BaseModel):
    topic_id: str


class CreateSubscriptionRequest(BaseModel):
    subscription_id: str
    topic_id: str
    push_endpoint: Optional[str] = None


class PublishMessageRequest(BaseModel):
    topic_id: str
    payload: Dict[str, Any]
