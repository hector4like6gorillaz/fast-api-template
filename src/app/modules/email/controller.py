from fastapi import APIRouter, Depends
from app.modules.email.service import EmailService
from app.modules.email.schemas import EmailRequest
from app.shared.schemas.standard_response import StandardResponse

router = APIRouter(prefix="/email", tags=["Email"])

def get_email_service():
    return EmailService()


@router.post("/send", response_model=StandardResponse)
async def send_email(request: EmailRequest, service: EmailService = Depends(get_email_service)):
    """Envía un correo usando template o body HTML"""
    await service.send_email(
        subject=request.subject,
        recipients=[request.to],
        body=request.body,
        template_name=request.template_name,
        template_context=request.template_context,
    )
    return StandardResponse(code=200, success=True, message="Correo enviado", data={})