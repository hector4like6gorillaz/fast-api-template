# FastAPI Template Pro

**Versión:** 0.2.0  
**Descripción:** Plantilla base de backend construida con FastAPI para servicios escalables, arquitectura modular, procesamiento asíncrono con workers, integración con Pub/Sub, almacenamiento tipo S3 (MinIO) y base de datos PostgreSQL.

Este template está diseñado para proyectos reales donde necesitas:

- Procesamiento en background
- Desacoplar lógica con eventos
- Escalar sin romper módulos existentes

---

## 🏗️ Arquitectura

Arquitectura modular inspirada en NestJS.

Cada módulo contiene:

- controller → endpoints
- service → lógica de negocio
- model → base de datos (SQLAlchemy)
- schemas → validación (Pydantic)

Características:

- Desacoplado (controller → service → integrations)
- Event-driven (Pub/Sub + workers)
- Persistencia de jobs
- Integraciones opcionales (no rompen la app si faltan)
- Respuestas estandarizadas

---

## 📁 Estructura del proyecto

```text
.
├── README.md
├── config
│   └── credentials
├── docker-compose.yml
├── src
│   ├── app
│   │   ├── api
│   │   ├── core
│   │   ├── db
│   │   ├── integrations
│   │   │   ├── gemini.py
│   │   │   ├── pubsub.py
│   │   │   └── storage.py
│   │   ├── jobs
│   │   │   └── process_images.py
│   │   ├── modules
│   │   │   ├── pubsub
│   │   │   │   ├── controller.py
│   │   │   │   ├── service.py
│   │   │   │   ├── model.py
│   │   │   │   └── schemas.py
│   │   │   └── email
│   │   ├── shared
│   │   │   ├── pagination
│   │   │   ├── exceptions
│   │   │   └── schemas
│   │   ├── workers
│   │   │   └── pubsub_worker.py
│   │   └── main.py
```

---

## ⚙️ Variables de entorno (.env.localdev)

```env
# --- Project Name ---
PROJECT_NAME=workspace-gcp-poc-template

# --- Project Variables ---
ENVIRONMENT_NAME=LOCALDEV
LOG_LEVEL=DEBUG
DANGER_MODE=True
CORS_ALLOWED_ORIGINS=*

# =========================================================
# 🪣 STORAGE (MINIO)
# =========================================================
STORAGE_PROVIDER=minio
STORAGE_BUCKET=workspace-templave-v1

MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=admin
MINIO_SECRET_KEY=password123
MINIO_SECURE=false

# =========================================================
# 🐇 PUB/SUB
# =========================================================
PUBSUB_EMULATOR_HOST=pubsub-emulator:8085

EXAMPLE_TOPIC_ID=example-topic
EXAMPLE_SUBSCRIPTION_ID=example-sub

# =========================================================
# 🗄️ DATABASE LOCAL
# =========================================================
DATABASE_URL=postgresql+asyncpg://admin:password@db:5432/app_db
DATABASE_SCHEMA=workspace
AUTO_CREATE_DB=true

# --- GCP Variables ---
GCP_PROJECT_ID=poc-realidad-alterada
GOOGLE_CLOUD_PROJECT=poc-realidad-alterada
GCP_LOCATION=

# --- Cloud Storage ---
CLOUDSTORAGE_ID=

# --- Cloud SQL Variables ---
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

## 🚀 Inicio rápido

```bash
docker-compose up --build -d
```

Accesos:

- API: http://localhost:8080
- Swagger: http://localhost:8080/docs

---

## 🧩 Flujo principal (Event-Driven)

### 1. Upload de archivos

- Se reciben archivos
- Se guardan en MinIO
- Se publica mensaje en Pub/Sub

### 2. Worker

- Escucha mensajes
- Procesa archivos
- Ejecuta lógica (validación, IA, parsing, etc.)
- Guarda resultado en DB

### 3. Persistencia

- Cada ejecución se guarda como WorkerJob

---

## 🧠 Módulo Pub/Sub

Endpoints:

```
POST   /pubsub/topic
POST   /pubsub/subscription
POST   /pubsub/publish
GET    /pubsub/topics
GET    /pubsub/subscriptions
GET    /pubsub/jobs
```

---

## 📦 Worker Jobs

Modelo que guarda:

- id
- job_type
- status (pending, processing, done, failed)
- payload
- result
- error
- created_at
- processed_at

Sirve para:

- auditoría
- debugging
- trazabilidad

---

## 📄 Paginación

Se usa helper:

```python
paginate(query, session, pagination, base_url, response_schema)
```

Ejemplo:

```
GET /pubsub/jobs?page=1&limit=10
```

Respuesta:

```json
{
  "results": [],
  "pagination": {
    "perPage": 10,
    "currentPage": 1,
    "totalPages": 1,
    "totalItems": 0,
    "nextPage": null,
    "prevPage": null
  }
}
```

---

## 🔌 Integraciones

### StorageService

- MinIO (local) o GCS
- Manejo de archivos

### PubSubService

- Emulator o GCP real
- Manejo de eventos

### GeminiService

- IA (opcional)

---

## ⚡ Worker

Archivo:

```
workers/pubsub_worker.py
```

Responsabilidad:

- consumir mensajes
- ejecutar jobs
- hacer ACK solo si éxito
- guardar resultados

---

## 🔄 Middleware

Formato estándar:

```json
{
  "code": 200,
  "success": true,
  "data": {},
  "message": ""
}
```

---

## ❗ Manejo de errores

Centralizado:

- ValidationError
- APIException
- HTTPException
- Exception global

---

## ⚡ WebSockets

Endpoints:

```
/ws/progress
/ws/echo
```

Uso:

- progreso en tiempo real
- notificaciones

---

## 🧪 Servicios en Docker

- PostgreSQL
- MinIO
- Pub/Sub Emulator
- API
- Worker

---

## 🧩 Uso del proyecto

Puede funcionar como:

### Backend independiente

- API REST
- procesamiento async
- jobs

### Parte de un sistema mayor

- microservicios
- pipelines de datos
- procesamiento con IA

---

## 📝 Notas

- Funciona sin GCP real (usa emuladores)
- Escalable a producción
- Modular y extensible
