from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from uuid import UUID

from app.modules.auth.enum.valid_roles import ValidRoles

from pydantic import BaseModel, EmailStr


class TokenRequest(BaseModel):

    token: str


class TokenPayload(BaseModel):
    id: int
    azure_oid: Optional[UUID] = None
    correo_usuario: EmailStr
    nombre_usuario: str
    rol_usuario: ValidRoles = ValidRoles.USER
    area_name: Optional[str] = None
    exp: datetime


class UsuarioData(BaseModel):
    """
    Standard user model for API responses (password excluded).

    Attributes:
        id (Optional[int]): The unique identifier for the user.
        azure_oid (UUID): The Azure Object ID for the user.
        nombre_usuario (str): The user's full name.
        rol_usuario (Optional[ValidRoles]): The user's role.
        area (Optional[str]): The user's area.
        correo_usuario (EmailStr): The user's email address.
        fecha_creacion (datetime): The timestamp when the user was created.
    """

    id: Optional[int] = None
    azure_oid: Optional[UUID] = None
    nombre_usuario: Optional[str] = None
    correo_usuario: EmailStr
    rol_usuario: Optional[ValidRoles] = None
    area_name: Optional[str] = None
    fecha_creacion: datetime


class UsuarioCreatePayload(BaseModel):
    """
    Define los campos requeridos para crear un usuario.
    """

    azure_oid: Optional[UUID] = Field(
        None,
        description="Object ID del usuario en Azure Entra ID",
        examples=["a3f6c8d2-4f3e-4a5e-9b1a-2e8d4c9a7f12"],
    )
    nombre_usuario: Optional[str] = Field(
        None, description="Nombre completo del usuario", examples=["Juan Perez"]
    )
    correo_usuario: EmailStr = Field(
        ...,
        description="Correo corporativo del usuario",
        examples=["devXX@anaseguros.com.mx"],
    )
    area_name: Optional[str] = Field(
        None, description="Área o departamento al que pertenece", examples=["Sistemas"]
    )
    rol_usuario: Optional[ValidRoles] = Field(
        default=ValidRoles.USER,
        description="Rol asignado al usuario",
        examples=["USER, ADMIN"],
    )
    password: Optional[str] = Field(
        None,
        description="Hashed password del usuario",
        examples=["1234PasswordNoSegura"],
    )
