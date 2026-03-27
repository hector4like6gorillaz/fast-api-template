from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, StreamingResponse, FileResponse
from app.shared.schemas.standard_response import StandardResponse


class ResponseWrapperMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)

        # NO tocar streams/files
        if isinstance(response, (StreamingResponse, FileResponse)):
            return response

        # Solo envolver dicts → convertir dicts en StandardResponse
        if hasattr(response, "body_iterator") or hasattr(response, "media_type"):
            # Solo dicts crudos
            if hasattr(response, "body"):
                try:
                    import json

                    data = json.loads(response.body.decode())
                except Exception:
                    return response
            else:
                return response
        else:
            # Si la respuesta es un dict directamente (endpoint returning dict)
            data = response

        # SI YA ES StandardResponse → NO tocar
        if isinstance(data, dict) and "code" in data and "success" in data:
            return JSONResponse(status_code=response.status_code, content=data)

        # SOLO envolver éxitos (2xx)
        if getattr(response, "status_code", 200) < 300:
            wrapped = StandardResponse(
                code=getattr(response, "status_code", 200),
                success=True,
                data=data,
                message="OK",
            )
            return JSONResponse(
                status_code=getattr(response, "status_code", 200),
                content=wrapped.model_dump(),
            )

        # Errores → no tocar
        return response
