# FastAPI Template Pro

**Versión:** 0.1.0  
**Descripción:** Plantilla base de backend construida con FastAPI para servicios escalables, integraciones con GCP, bases de datos PostgreSQL, servicios de IA (Vertex/Gemini) y arquitectura modular inspirada en NestJS.

Este template está pensado para **proyectos industriales**, permitiendo crecer por módulos sin romper nada si algunas integraciones aún no están configuradas.

---

## 🏗️ Arquitectura

El proyecto sigue una **arquitectura modular inspirada en NestJS**, donde cada módulo contiene todo lo que le pertenece (controller, service, repository, model, schemas).

- Los servicios pueden ser compartidos entre módulos si es necesario.
- Cada módulo puede ser independiente o depender de servicios globales como `GeminiService`, `PubSubService`, `StorageService` o `EmailService`.
- Middleware global y manejo de excepciones centralizado permiten respuestas consistentes sin necesidad de repetir código en cada endpoint.
- La aplicación está diseñada para **no explotar si alguna integración no está presente**, permitiendo desarrollo incremental.

### Estructura de carpetas del proyecto

```text
.
├── README.md
├── config
│   └── credentials
│       └── sgc-dev.json
├── docker-compose.yml
├── images
├── pyproject.toml
└── src
    ├── app
    │   ├── Dockerfile
    │   ├── __init__.py
    │   ├── api
    │   │   ├── __init__.py
    │   │   ├── router.py
    │   │   └── v1
    │   │       └── router.py
    │   ├── core
    │   │   ├── __init__.py
    │   │   ├── database.py
    │   │   ├── dependencies.py
    │   │   ├── security.py
    │   │   └── settings.py
    │   ├── db
    │   │   ├── base.py
    │   │   └── session.py
    │   ├── integrations
    │   │   ├── __init__.py
    │   │   ├── gemini.py
    │   │   ├── pubsub.py
    │   │   └── storage.py
    │   ├── jobs
    │   │   ├── __init__.py
    │   │   └── process_images.py
    │   ├── main.py
    │   ├── modules
    │   │   ├── __init__.py
    │   │   ├── email
    │   │   │   ├── __init__.py
    │   │   │   ├── controller.py
    │   │   │   ├── schemas.py
    │   │   │   ├── service.py
    │   │   │   └── templates
    │   │   │       └── welcome.html
    │   │   └── hellow
    │   │       ├── __init__.py
    │   │       ├── controller.py
    │   │       ├── model.py
    │   │       ├── repository.py
    │   │       ├── schemas.py
    │   │       └── service.py
    │   ├── shared
    │   │   ├── exceptions
    │   │   │   ├── __init__.py
    │   │   │   ├── api_error.py
    │   │   │   ├── gemini_errors.py
    │   │   │   ├── pubsub_errors.py
    │   │   │   ├── resource_errors.py
    │   │   │   ├── server_errors.py
    │   │   │   └── validation_errors.py
    │   │   ├── handlers
    │   │   │   ├── __init__.py
    │   │   │   └── exceptions_handlers.py
    │   │   ├── llm
    │   │   │   ├── __init__.py
    │   │   │   ├── llm_service.py
    │   │   │   ├── prompt.py
    │   │   │   ├── prompts
    │   │   │   │   └── hellow_prompt.py
    │   │   │   └── schema.py
    │   │   ├── middleware
    │   │   │   ├── __init__.py
    │   │   │   └── reponse_wrapper.py
    │   │   ├── pagination
    │   │   │   └── pagination.py
    │   │   └── schemas
    │   │       └── standard_response.py
    │   ├── utils
    │   │   ├── helpers.py
    │   │   └── logger.py
    │   └── websocket
    │       ├── manager.py
    │       └── routes.py
    └── tests
```

---

## ⚙️ Variables de entorno y Conexión a Base de Datos

Las variables principales se manejan en el archivo `.env.localdev`. La aplicación valida las variables críticas al iniciar y loggea advertencias si faltan, sin detener la ejecución (la aplicación **no explota** si faltan integraciones).

### 🧠 Estrategia de Conexión a Base de Datos (Local vs Cloud)

El sistema de base de datos tiene una estrategia de inicialización progresiva (`LOCAL → CLOUD → NONE`):

1. **🟢 Local:** Si la variable `DATABASE_URL` tiene valor, el sistema se conectará a esa ruta. Es ideal para levantar la base de datos localmente con Docker.
2. **☁️ Cloud SQL:** Si `DATABASE_URL` está comentada o vacía, el sistema intentará conectarse automáticamente a Google Cloud SQL usando las variables `CLOUDSQL_*` y el conector asíncrono.
3. **⚠️ None:** Si ninguna configuración es válida o faltan las credenciales de GCP, el módulo emitirá un warning en los logs pero **permitirá que la aplicación arranque** sin base de datos (ideal para trabajar en módulos desconectados).

### Ejemplo del archivo `.env`

```env
# --- Project Variables ---
ENVIRONMENT_NAME=LOCALDEV
LOG_LEVEL=DEBUG
DANGER_MODE=True
CORS_ALLOWED_ORIGINS=

# --- local bd configs ---
# Si esta variable existe, tiene prioridad sobre Cloud SQL
DATABASE_URL=postgresql+asyncpg://admin:password@db:5432/app_db

# --- GCP Variables ---
GCP_PROJECT_ID=
GCP_LOCATION=

# --- Pub/Sub ---
EXTRACCION_TOPIC_ID=
EXTRACCION_SUBSCRIPTION_ID=

# --- Cloud Storage ---
CLOUDSTORAGE_ID=

# --- Cloud SQL Variables (Se usan si DATABASE_URL está vacío) ---
CLOUDSQL_ID=
CLOUDSQL_DB_NAME=
CLOUDSQL_DB_SCHEMA=
CLOUDSQL_DB_USER=
CLOUDSQL_DB_PASS=
CLOUDSQL_DB_HOST=
CLOUDSQL_DB_PORT=
CLOUDSQL_INSTANCE_CONNECTION_NAME=

# --- Security Variables ---
JWT_SECRET_KEY=
JWT_ALGORITHM=

###############################
# --- External API Services ---
###############################

# --- Azure Client Credentials ---
AZURE_CLIENT_ID=
AZURE_JWKS_URL=
AZURE_JWKS_KEYS_URL=

# --- Email ---
EMAIL=
SMTP_PASSWORD=
```

---

## 🚀 Inicio rápido y comandos útiles

Levantar la API en modo desarrollo con Docker:

```bash
docker-compose up --build -d
```

### Acceder a la API

- **URL Base:** `http://localhost:8080/`
- **Swagger UI:** `http://localhost:8080/docs`

#### Endpoints base

- `/` → Retorna mensaje de prueba y el entorno actual.
- `/health` → Retorna el estado de los servicios integrados (`gemini`, `pubsub`, `storage`).

---

## 📦 Dependencias principales

- **FastAPI** – Framework principal
- **Uvicorn** – ASGI server
- **Pydantic v2** – Validación y schemas
- **SQLAlchemy** – ORM
- **asyncpg / pg8000** – PostgreSQL
- **GCP:** `google-genai`, `google-cloud-storage`, `google-cloud-pubsub`
- **Autenticación:** `python-jose`, `passlib`, `email-validator`
- **Logging:** `python-json-logger`, `colorlog`
- **Utilidades:** `fastapi-mail` (Email), `openpyxl`, `pandas`, `sendgrid`
- **Testing:** `pytest`, `pytest-asyncio`, `httpx`

---

## 📚 Módulos de la Aplicación

### 1. Ejemplo de módulo: `hellow`

Este módulo ilustra cómo organizar un módulo de negocio dentro del template y cómo inyectar servicios de otros módulos (ej. `EmailService`):

#### Ejemplo de endpoints en `controller.py`:

```python
from fastapi import APIRouter, Depends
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
    template_context = {"NOMBRE_USUARIO": "Hermoso Desarrollador", "TEMPLATE": "welcome.html"}

    email="balan.huchin.3@gmail.com"
    # Llamamos al servicio de Email
    await email_service.send_email(
        subject="¡Bienvenido a Hellow!",
        recipients=[email],  # aquí puedes reemplazar con lista dinámica
        template_name="welcome.html",
        template_context=template_context,
    )

    return StandardResponse(
        code=200,
        success=True,
        message="Correo enviado exitosamente usando template 'welcome.html'",
        data={"template": "welcome.html", "recipients": [email]},
    )
```

### 2. Módulo de Email

El módulo de Email permite enviar correos electrónicos utilizando plantillas HTML o mensajes en texto plano. Está basado en la librería **FastAPI-Mail**, lo que lo hace flexible para integrarse con diferentes servicios de correo (Gmail, Outlook, SMTP genérico, etc.).

#### ✨ Funcionalidades

- **Múltiples destinatarios:** Se puede enviar a un solo correo o a una lista. El asunto y el cuerpo del mensaje se definen dinámicamente.
- **Plantillas HTML dinámicas:**
  - Permite usar plantillas ubicadas en `src/app/modules/email/templates`.
  - Se pasan variables al template mediante un diccionario (ej. `{"NOMBRE_USUARIO": "Héctor", "LINK": "https://..."}`) y se reemplazan en el HTML usando `{{ NOMBRE_USUARIO }}`.
  - Facilita tener templates genéricos y reutilizables.
- **Configuración por variables de entorno:** Soporta conexiones seguras TLS/SSL (`EMAIL`, `SMTP_PASSWORD`, `MAIL_SERVER`, `MAIL_PORT`).

#### 🚀 Ejemplo de controlador en `email/controller.py`

Además de ser utilizado por otros módulos, el módulo de Email tiene su propio endpoint que puede recibir peticiones (requests validados por `EmailRequest`) y procesar envíos directamente:

```python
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
```

> **Nota:** La librería maneja el envío de manera **asíncrona**, por lo que se integra de manera natural con FastAPI y otros procesos sin bloquear la aplicación.

### 3. Paginación

Los endpoints que devuelven listas pueden usar el esquema `PaginatedResult` (ubicado en `shared/pagination`) para entregar datos con metadatos útiles como: `currentPage`, `totalPages`, `totalItems`, etc.

---

## 🧩 Integraciones

- **GeminiService** – Conexión con modelos de IA en GCP.
- **PubSubService** – Manejo de topics y subscriptions de GCP.
- **StorageService** – Interacción con Google Cloud Storage.

> Cada servicio tiene métodos `start()`, `shutdown()` y opcionalmente `check()` para health checks.  
> La app puede iniciarse aunque alguna integración falle; el endpoint de health reportará `not_configured`.

---

## 🔄 Middleware y Excepciones

- **Middleware global:** `ResponseWrapperMiddleware` envuelve automáticamente las respuestas exitosas en un `StandardResponse`.
- **Excepciones centralizadas:**
  - `APIException` → Errores de negocio.
  - `RequestValidationError` → Validaciones de Pydantic.
  - `HTTPException` → Errores estándar HTTP.
  - `Exception` → Cualquier otro error inesperado (Server Errors).

---

## ⚡ WebSocket

El proyecto incluye soporte base para WebSockets estructurado en la carpeta `src/app/websocket/`, ideal para notificaciones en tiempo real, barras de progreso o chats. Si el requerimiento crece, se puede escalar fácilmente desde esta base.

### Archivos principales:

- **`manager.py`:** Contiene la clase `ConnectionManager` encargada de mantener la lista de conexiones activas, aceptar nuevos clientes, desconectarlos de forma segura y enviar mensajes (personales o en broadcast).
- **`routes.py`:** Define los endpoints de conexión para los clientes.

### Endpoints de demostración incluidos:

Actualmente cuenta con dos endpoints listos para probar la conexión bidireccional:

#### 1. Simulador de Progreso (`/ws/progress`)

Envía automáticamente un contador de 0 a 100 al cliente cada medio segundo. Excelente base para simular el progreso de tareas asíncronas largas (ej. procesamiento de archivos en background).

```python
@router.websocket("/ws/progress")
async def websocket_progress(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        progress = 0
        while True:
            await manager.send_personal_message(f"{progress}", websocket)
            await asyncio.sleep(0.5)
            progress = (progress + 5) % 105
    except Exception:
        pass
    finally:
        manager.disconnect(websocket)
```

#### 2. Eco (`/ws/echo`)

Escucha los mensajes enviados por el cliente y los devuelve inmediatamente con el prefijo "Repito mensaje: ". Ideal para validar que la conexión bidireccional está funcionando.

```python
@router.websocket("/ws/echo")
async def websocket_echo(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_personal_message(f"Repito mensaje: {data}", websocket)
    except Exception:
        pass
    finally:
        manager.disconnect(websocket)
```

---

## 📝 TODO / Próximos pasos

- [ ] Endpoints adicionales para módulos de ejemplo.
- [ ] Conectar y definir rutas del WebSocket manager.
- [ ] Autenticación JWT completa (rutas de login/registro). -[ ] Servicios de jobs programados activos (cron jobs).
- [ ] Conexión con otros microservicios (si aplica).
- [ ] Documentación de API detallada.
