"""
main.py — Punto de entrada del backend.

En Render todo corre en el mismo puerto (PORT):
  • ws://host/     → WebSocket del juego
  • GET /start     → inicia conexión a TikTok Live
  • GET /stop      → desconecta TikTok
  • GET /status    → estado actual

Localmente:
  • WS en ws://localhost:8765
  • HTTP en http://localhost:8080
"""

import os
import sys
import asyncio
import logging

# Render asigna PORT para el servidor HTTP público
HTTP_PORT = int(os.environ.get("PORT", 8080))
WS_PORT   = int(os.environ.get("WS_PORT", 8765))

# Soporte para ejecución directa (python main.py) y como módulo (-m backend.main)
if __package__:
    from .ws_server     import start_server
    from .tiktok_client import connect_tiktok, disconnect_tiktok
    from .http_server   import create_app
else:
    sys.path.insert(0, os.path.dirname(__file__))
    from ws_server     import start_server
    from tiktok_client import connect_tiktok, disconnect_tiktok
    from http_server   import create_app

from aiohttp import web

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("bot")


async def main() -> None:
    # ── WebSocket (puerto interno fijo) ────────────────────────
    ws_server = await start_server()
    log.info("WebSocket listo ✅  →  ws://0.0.0.0:%d", WS_PORT)

    # ── HTTP con endpoints de control (puerto PORT de Render) ──
    app    = create_app(connect_tiktok, disconnect_tiktok)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", HTTP_PORT)
    await site.start()
    log.info("HTTP listo ✅  →  http://0.0.0.0:%d", HTTP_PORT)
    log.info("  GET /start  → inicia conexión a TikTok Live")
    log.info("  GET /stop   → desconecta")
    log.info("  GET /status → estado")

    # ── Mantener todo activo ───────────────────────────────────
    await ws_server.wait_closed()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Backend detenido.")
