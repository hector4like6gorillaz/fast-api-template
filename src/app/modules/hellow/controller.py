from fastapi import APIRouter, Depends
from app.modules.hellow.service import HellowService
from app.modules.email.service import EmailService

from app.shared.schemas.standard_response import StandardResponse

router = APIRouter(prefix="/hellow", tags=["Hellow"])


def get_service():
    return HellowService()


@router.get("/", response_model=StandardResponse[dict])
async def hellow(service: HellowService = Depends(get_service)):
    """Endpoint clásico hellow"""
    data = await service.get_hellow()
    return StandardResponse(code=200, success=True, data=data, message="OK")


@router.get("/email-hellow", response_model=StandardResponse[dict])
async def email_hellow(
    email_service: EmailService = Depends(EmailService),
):
    """
    Endpoint que envía un correo de hellow usando el template 'welcome.html'
    con variables dinámicas y retorna 200 si se envió correctamente.
    """

    template_context = {
        "NOMBRE_USUARIO": "Hermoso Desarrollador",
        "TEMPLATE": "welcome.html",
    }

    emails = "Agrega aqui tu correo y claro tener configurado las variables de entorno para que funcione este modulo"

    await email_service.send_email(
        subject="¡Bienvenido a Hellow!",
        recipients=[emails],
        template_name="welcome.html",
        template_context=template_context,
    )

    return StandardResponse(
        code=200,
        success=True,
        message="Correo enviado exitosamente usando template 'welcome.html'",
        data={"template": "welcome.html", "recipients": [emails]},
    )
