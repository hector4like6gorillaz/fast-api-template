from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from typing import List, Optional
from pydantic.networks import EmailStr
from app.core.settings import get_settings


class EmailService:
    def __init__(self):
        settings = get_settings()
        # fallback seguro para que no rompa si settings.EMAIL no es válido
        safe_email = (
            settings.EMAIL
            if settings.EMAIL and "@" in settings.EMAIL
            else "no-reply@example.com"
        )

        self.conf = ConnectionConfig(
            MAIL_USERNAME=safe_email,
            MAIL_PASSWORD=(
                settings.SMTP_PASSWORD.get_secret_value()
                if settings.SMTP_PASSWORD
                else ""
            ),
            MAIL_FROM=safe_email,
            MAIL_PORT=587,
            MAIL_SERVER="smtp.gmail.com",
            MAIL_STARTTLS=True,  # antes MAIL_TLS
            MAIL_SSL_TLS=False,  # antes MAIL_SSL
            USE_CREDENTIALS=True,
            TEMPLATE_FOLDER="./src/app/modules/email/templates",
        )
        self.fm = FastMail(self.conf)

    async def send_email(
        self,
        subject: str,
        recipients: List[EmailStr],
        body: Optional[str] = None,
        template_name: Optional[str] = None,
        template_context: Optional[dict] = None,
    ):
        if template_name:
            message = MessageSchema(
                subject=subject,
                recipients=recipients,
                template_body=template_context or {},
                subtype="html",
            )
            await self.fm.send_message(message, template_name=template_name)
        else:
            # fallback si solo mandas body HTML directo
            message = MessageSchema(
                subject=subject,
                recipients=recipients,
                body=body or "",
                subtype="html",
            )
            await self.fm.send_message(message)
