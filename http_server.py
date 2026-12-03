"""
http_server.py — Servidor HTTP mínimo para control del backend.

Endpoints:
  GET /start   → Inicia la conexión a TikTok Live si no está activa
  GET /stop    → Desconecta de TikTok Live
  GET /status  → Devuelve el estado actual de la conexión
"""

import asyncio
import logging

from aiohttp import web

log = logging.getLogger("bot.http")

# Estado compartido
_state = {
    "connected": False,
    "task":      None,   # asyncio.Task de connect_tiktok
}


def create_app(connect_fn, disconnect_fn) -> web.Application:
    """
    Crea la app aiohttp.
    connect_fn    → coroutine que conecta a TikTok (de tiktok_client)
    disconnect_fn → coroutine que desconecta (de tiktok_client)
    """
    app = web.Application()

    async def start(request: web.Request) -> web.Response:
        if _state["connected"]:
            return web.json_response({"ok": False, "msg": "Ya está conectado al live."})

        log.info("🟢  /start recibido — conectando a TikTok…")
        _state["task"] = asyncio.create_task(_run_connect(connect_fn))
        return web.json_response({"ok": True, "msg": "Iniciando conexión a TikTok Live…"})

    async def stop(request: web.Request) -> web.Response:
        if not _state["connected"]:
            return web.json_response({"ok": False, "msg": "No hay conexión activa."})

        log.info("🔴  /stop recibido — desconectando…")
        await disconnect_fn()
        return web.json_response({"ok": True, "msg": "Desconectado de TikTok Live."})

    async def status(request: web.Request) -> web.Response:
        return web.json_response({
            "ok":        True,
            "connected": _state["connected"],
            "msg":       "Conectado al live ✅" if _state["connected"] else "Sin conexión activa.",
        })

    app.router.add_get("/start",  start)
    app.router.add_get("/stop",   stop)
    app.router.add_get("/status", status)

    return app


async def _run_connect(connect_fn):
    """Corre connect_fn y actualiza el estado."""
    _state["connected"] = True
    try:
        await connect_fn()
    except Exception as exc:
        log.error("Error en conexión TikTok: %s", exc)
    finally:
        _state["connected"] = False
        log.info("Conexión TikTok finalizada.")
