"""
avatar.py — Descarga y caché de avatares de TikTok.

Convierte la URL del avatar a un data URI base64 para enviarlo
al frontend sin necesidad de CORS.
"""

import asyncio
import base64
import logging
from urllib.request import Request, urlopen

log = logging.getLogger("bot.avatar")

# Caché en memoria: { unique_id: "data:image/jpeg;base64,..." }
_cache: dict[str, str] = {}


async def get_avatar_b64(unique_id: str, url: str) -> str:
    """
    Devuelve el avatar en base64 desde la caché o lo descarga.
    Nunca lanza excepción: devuelve cadena vacía si falla.
    """
    if unique_id in _cache:
        return _cache[unique_id]
    b64 = await _fetch_avatar_b64(url)
    if b64:
        _cache[unique_id] = b64
    return b64


async def _fetch_avatar_b64(url: str) -> str:
    """Descarga la imagen en un hilo de fondo y la devuelve como data URI."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _download, url)


def _download(url: str) -> str:
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=5) as resp:
            raw  = resp.read()
            mime = resp.headers.get_content_type() or "image/jpeg"
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:{mime};base64,{b64}"
    except Exception as exc:
        log.warning("No se pudo descargar avatar %s: %s", url, exc)
        return ""
