from typing import Type
from app.shared.llm.prompt import Prompt
from app.shared.schemas.standard_response import StandardResponse
from pydantic import BaseModel


class HellowOutput(BaseModel):
    message: str
    model: str


class HellowPrompt(Prompt):

    @property
    def prompt_code(self) -> str:
        return "HELLOW_PROMPT_V1"

    @property
    def prompt_text(self) -> str:
        return """
Eres un Senior Backend Developer experto.

Responde únicamente en JSON con este formato exacto:

{
  "message": "string",
  "model": "string"
}

Reglas:
- message debe ser: "hellow world :) desde Gemini"
- model debe ser el nombre del modelo que estás usando
- no agregues nada fuera del JSON
"""

    @property
    def temperature_value(self) -> float:
        return 0.2

    @property
    def schema_class(self) -> Type[BaseModel]:
        return HellowOutput