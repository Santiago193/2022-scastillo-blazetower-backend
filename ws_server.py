"""
ws_server.py — Servidor WebSocket multi-cliente.

Gestiona conexiones entrantes y expone broadcast() para
enviar mensajes JSON a todos los clientes conectados.
"""

import asyncio
import json
import logging

import websockets
from websockets import WebSocketServerProtocol

from .config import WS_HOST, WS_PORT

log = logging.getLogger("bot.ws")

# Conjunto de clientes conectados
_clients: set[WebSocketServerProtocol] = set()


async def handler(websocket: WebSocketServerProtocol) -> None:
    """Registra y mantiene cada conexión WebSocket."""
    _clients.add(websocket)
    log.info(
        "Cliente WS conectado: %s  (%d total)",
        websocket.remote_address,
        len(_clients),
    )
    try:
        await websocket.wait_closed()
    finally:
        _clients.discard(websocket)
        log.info("Cliente WS desconectado. (%d restantes)", len(_clients))


async def broadcast(payload: dict) -> None:
    """Serializa payload como JSON y lo envía a todos los clientes."""
    if not _clients:
        return
    message = json.dumps(payload, ensure_ascii=False)
    results = await asyncio.gather(
        *[client.send(message) for client in list(_clients)],
        return_exceptions=True,
    )
    for r in results:
        if isinstance(r, Exception):
            log.warning("Error al enviar a un cliente: %s", r)


async def start_server() -> websockets.WebSocketServer:
    """Inicia el servidor y devuelve el objeto server para esperar su cierre."""
    log.info("Iniciando servidor WebSocket en ws://%s:%d", WS_HOST, WS_PORT)
    return await websockets.serve(handler, WS_HOST, WS_PORT)
