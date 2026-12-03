"""
main.py — Punto de entrada del backend.
Funciona tanto como módulo (python -m backend.main) como script directo (python main.py).
"""

import os
import sys

# Render asigna el puerto via la variable PORT
if "PORT" in os.environ:
    os.environ.setdefault("WS_PORT", os.environ["PORT"])

import asyncio
import logging

# Soporte para ejecución directa (python main.py) y como módulo (-m backend.main)
if __package__:
    from .ws_server     import start_server
    from .tiktok_client import connect_tiktok
else:
    sys.path.insert(0, os.path.dirname(__file__))
    from ws_server     import start_server
    from tiktok_client import connect_tiktok

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("bot")


async def main() -> None:
    ws_server = await start_server()
    log.info("Servidor WebSocket listo ✅")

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
