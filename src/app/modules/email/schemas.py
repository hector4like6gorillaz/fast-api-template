from pydantic import BaseModel, EmailStr
from typing import Optional, Dict

class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    template_name: Optional[str] = None  
    template_context: Optional[Dict] = None
    body: Optional[str] = None 