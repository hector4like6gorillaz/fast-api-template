from fastapi import APIRouter, Depends, Request
from app.modules.hellow.service import HellowService
from app.modules.email.service import EmailService
from app.core.dependencies import get_llm_service
from app.shared.schemas.standard_response import StandardResponse

router = APIRouter(prefix="/hellow", tags=["Hellow"])


def get_service(llm_service=Depends(get_llm_service)):
    return HellowService(llm_service)


@router.get("/", response_model=StandardResponse[dict])
async def hellow(service: HellowService = Depends(get_service)):
    """Endpoint clásico hellow"""
    data = await service.get_hellow()
    return StandardResponse(code=200, success=True, data=data, message="OK")


@router.get("/ai-hellow", response_model=StandardResponse[dict])
async def ai_hellow(llm=Depends(get_llm_service)):
    """Endpoint hellow con IA"""
    service = HellowService(llm)
    data = await service.get_hellow_ai()
    return StandardResponse(code=200, success=True, data=data, message="OK")


@router.get("/email-hellow", response_model=StandardResponse[dict])
async def email_hellow(
    hellow_service: HellowService = Depends(get_service),
    email_service: EmailService = Depends(EmailService),
):
    """
    Endpoint que envía un correo de hellow usando el template 'welcome.html'
    con variables dinámicas y retorna 200 si se envió correctamente.
    """
    # Datos dinámicos para el template
    template_context = {
        "NOMBRE_USUARIO": "Hermoso Desarrollador",
        "TEMPLATE": "welcome.html",
    }

    email = "Agrega aqui tu correo y claro tener configurado las variables de entorno para que funcione este modulo"
    # Llamamos al servicio de Email
    await email_service.send_email(
        subject="¡Bienvenido a Hellow!",
        recipients=[
            email
        ],  # DESTINATARIO(S): aquí puedes reemplazar con lista dinámica de emails, solo se tiene 1 para el ejemplo
        template_name="welcome.html",
        template_context=template_context,
    )

    return StandardResponse(
        code=200,
        success=True,
        message="Correo enviado exitosamente usando template 'welcome.html'",
        data={"template": "welcome.html", "recipients": [email]},
    )


@router.get("/test-storage")
async def test_storage(request: Request):
    storage = request.app.state.services["storage"]

    files = await storage.list_files("")

    return {"files": files}
