from pydantic import BaseModel
from typing import List


class UploadResponse(BaseModel):
    folder_id: str
    files: List[str]