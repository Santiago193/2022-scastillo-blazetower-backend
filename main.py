"""
main.py — Punto de entrada del backend.

Uso:
    pip install -r requirements.txt
    python -m backend.main

Variables de entorno (opcionales):
    TIKTOK_USERNAME   → tu @ de TikTok (sin el @)
    WS_PORT           → puerto del servidor WebSocket (default: 8765)
    WS_HOST           → host del servidor WebSocket (default: 0.0.0.0)
"""

import os
# Render asigna el puerto via la variable PORT
if "PORT" in os.environ:
    os.environ.setdefault("WS_PORT", os.environ["PORT"])

import asyncio
import logging

from .ws_server     import start_server
from .tiktok_client import connect_tiktok

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("bot")


async def main() -> None:
    # Arranca el servidor WS primero
    ws_server = await start_server()
    log.info("Servidor WebSocket listo ✅")

    # Corre TikTok y el servidor WS en paralelo
    # Si TikTok falla, el WS sigue activo para debug con teclado
    await asyncio.gather(
        connect_tiktok(),
        ws_server.wait_closed(),
        return_exceptions=True,
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Backend detenido.")
