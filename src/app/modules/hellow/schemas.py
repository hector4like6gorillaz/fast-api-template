from pydantic import BaseModel


# ==============================
# --- CRUD Schemas ---
# ==============================


class HellowResponse(BaseModel):
    message: str


# ==============================
# --- AI Schemas ---
# ==============================


class HellowAIResponse(BaseModel):
    message: str
    model: str


# ==============================
# --- Internal / Service Schemas ---
# ==============================


class HellowInternalData(BaseModel):
    raw_text: str
