from fastapi import Request, Depends
from app.integrations.gemini import GeminiService
from app.shared.llm.llm_service import LLMService


# =========================================================
# 🔌 GET GEMINI FROM APP STATE (REUTILIZA INSTANCIA)
# =========================================================
def get_gemini_service(request: Request) -> GeminiService:
    gemini = request.app.state.services.get("gemini")

    if not gemini:
        raise Exception("Gemini service is not available")

    return gemini


# =========================================================
# 🧠 LLM SERVICE (usa Gemini existente)
# =========================================================
def get_llm_service(
    gemini_service: GeminiService = Depends(get_gemini_service),
) -> LLMService:
    return LLMService(gemini_service)
