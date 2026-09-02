import asyncio
from fastapi import APIRouter, WebSocket
from starlette.websockets import WebSocketDisconnect

from app.utils.logger import get_logger
from .manager import manager

router = APIRouter()
logger = get_logger()


# Demo 0-100
@router.websocket("/ws/progress")
async def websocket_progress(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        progress = 0
        while True:
            await manager.send_personal_message(f"{progress}", websocket)
            await asyncio.sleep(0.5)
            progress = (progress + 5) % 105

    except WebSocketDisconnect:
        logger.info("❌ Cliente cerró conexión (/ws/progress)")

    except Exception as e:
        logger.warning(f"⚠️ Error en /ws/progress: {e}")

    finally:
        manager.disconnect(websocket)


# Demo eco
@router.websocket("/ws/echo")
async def websocket_echo(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            logger.info(f"📩 Mensaje recibido: {data}")

            await manager.send_personal_message(f"Repito mensaje: {data}", websocket)

    except WebSocketDisconnect:
        logger.info("❌ Cliente cerró conexión (/ws/echo)")

    except Exception as e:
        logger.warning(f"⚠️ Error en /ws/echo: {e}")

    finally:
        manager.disconnect(websocket)
