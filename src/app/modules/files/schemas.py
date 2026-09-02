from pydantic import BaseModel, ConfigDict, Field
from typing import List


class UploadResponse(BaseModel):
    folder_id: str
    files: List[str]


class FilesUploadedMessage(BaseModel):
    """
    Pub/Sub message published to ``EXAMPLE_TOPIC_ID`` (``example-topic``) after
    files are uploaded to object storage.

    ⚠️ SHARED CROSS-REPO CONTRACT
    This model is mirrored, independently, by the workers repository as
    ``worker_system.workers.example.schemas.ExampleMessage``. The two are NOT
    imported across repos — they are kept in sync by hand. Any change here
    (field name, type, required/optional) MUST be reflected there.

    Wire format: UTF-8 JSON, no Pub/Sub attributes, e.g.
        {"folder_id": "1b9d...uuid...", "files": ["vehicles/<folder_id>/a_<uuid>.jpg"]}
    """

    model_config = ConfigDict(extra="forbid")

    folder_id: str = Field(
        ...,
        description="UUIDv4-formatted id of the upload folder (transmitted as a string).",
    )
    files: List[str] = Field(
        ...,
        description=(
            "Object names (keys) inside STORAGE_BUCKET, not URLs or local paths. "
            "The backend only publishes this message when the list is non-empty."
        ),
    )
