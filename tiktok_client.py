"""
tiktok_client.py — Conexión a TikTok Live y procesamiento de eventos.

Escucha:
  • CommentEvent  → busca emojis del catálogo en el texto del comentario
  • FollowEvent   → dispara un ataque de recompensa al nuevo seguidor

Ya NO depende de GiftEvent (requiere 1000 seguidores en TikTok).
"""

import logging
import time

from TikTokLive import TikTokLiveClient
from TikTokLive.events import (
    CommentEvent,
    ConnectEvent,
    DisconnectEvent,
    FollowEvent,
)

try:
    from .avatar import get_avatar_b64
    from .config import (
        EMOJI_CATALOG, EMOJI_COOLDOWN_S, FOLLOW_COOLDOWN_S,
        FOLLOW_GIFT, FOLLOW_EXTRA_SECONDS, TIKTOK_USERNAME,
    )
    from .ws_server import broadcast
except ImportError:
    from avatar import get_avatar_b64
    from config import (
        EMOJI_CATALOG, EMOJI_COOLDOWN_S, FOLLOW_COOLDOWN_S,
        FOLLOW_GIFT, FOLLOW_EXTRA_SECONDS, TIKTOK_USERNAME,
    )
    from ws_server import broadcast

log = logging.getLogger("bot.tiktok")

# ── Cooldowns ─────────────────────────────────────────────────────
# { unique_id: timestamp_último_disparo }
_emoji_cooldowns:  dict[str, float] = {}
_follow_cooldowns: dict[str, float] = {}

# ── Cliente ───────────────────────────────────────────────────────
client = TikTokLiveClient(unique_id=TIKTOK_USERNAME)


# ── Helpers ───────────────────────────────────────────────────────

def _extract_emojis(text: str) -> list[str]:
    """Devuelve la lista de emojis del catálogo presentes en el texto."""
    return [emoji for emoji in EMOJI_CATALOG if emoji in text]


async def _send_attack(gift_name: str, user: str, nickname: str,
                       extra_seconds: int, avatar_b64: str, source: str) -> None:
    """Construye el payload y hace broadcast."""
    log.info(
        "⚡  %s → %s%s  de @%s  [%s]",
        source,
        gift_name,
        f" +{extra_seconds}s" if extra_seconds else "",
        user,
        source,
    )
    await broadcast({
        "type":          "GIFT_EVENT",
        "user":          user,
        "nickname":      nickname,
        "gift_name":     gift_name,
        "action":        "add_time" if gift_name == "add_time" else gift_name.lower().replace(" ", "_"),
        "extra_seconds": extra_seconds,
        "count":         1,
        "avatar_b64":    avatar_b64,
        "timestamp":     int(time.time()),
    })


async def _get_avatar(event_user) -> str:
    try:
        url_list = event_user.avatar_thumb.url_list if event_user else []
        if url_list:
            uid = event_user.unique_id if event_user else "anon"
            return await get_avatar_b64(uid, url_list[0])
    except Exception as exc:
        log.warning("Error obteniendo avatar: %s", exc)
    return ""


# ── Handlers ─────────────────────────────────────────────────────

@client.on(ConnectEvent)
async def on_connect(_event: ConnectEvent) -> None:
    log.info("Conectado al directo de @%s ✅", TIKTOK_USERNAME)


@client.on(DisconnectEvent)
async def on_disconnect(_event: DisconnectEvent) -> None:
    log.warning("Desconectado del directo de TikTok.")


@client.on(CommentEvent)
async def on_comment(event: CommentEvent) -> None:
    """
    Dispara un ataque cuando el comentario contiene al menos un emoji
    del catálogo. Se aplica cooldown individual para evitar spam.
    Si el mismo comentario tiene varios emojis, solo se usa el primero
    encontrado (más prioritario según el orden del catálogo).
    """
    user     = event.user.unique_id if event.user else "anonymous"
    nickname = event.user.nickname  if event.user else user
    text     = (event.comment or "").strip()

    found = _extract_emojis(text)
    if not found:
        return

    now = time.time()
    last = _emoji_cooldowns.get(user, 0)
    if now - last < EMOJI_COOLDOWN_S:
        log.debug("💬  Cooldown activo para @%s — ignorado", user)
        return

    _emoji_cooldowns[user] = now

    # Usar el primer emoji que matchea para determinar el ataque
    emoji = found[0]
    gift_name, extra_seconds = EMOJI_CATALOG[emoji]

    log.info("💬  Emoji '%s' detectado en comentario de @%s → %s", emoji, user, gift_name)

    avatar_b64 = await _get_avatar(event.user)

    await _send_attack(gift_name, user, nickname, extra_seconds, avatar_b64,
                       source=f"comment:{emoji}")


@client.on(FollowEvent)
async def on_follow(event: FollowEvent) -> None:
    """
    Dispara un ataque de recompensa cuando alguien sigue el canal.
    Se aplica un cooldown largo para que el mismo usuario no dispare
    varias veces si TikTok envía el evento duplicado.
    """
    user     = event.user.unique_id if event.user else "anonymous"
    nickname = event.user.nickname  if event.user else user

    now = time.time()
    if now - _follow_cooldowns.get(user, 0) < FOLLOW_COOLDOWN_S:
        return

    _follow_cooldowns[user] = now
    log.info("❤️  Nuevo seguidor: @%s → %s", user, FOLLOW_GIFT)

    avatar_b64 = await _get_avatar(event.user)

    await _send_attack(FOLLOW_GIFT, user, nickname, FOLLOW_EXTRA_SECONDS,
                       avatar_b64, source="follow")


# ── Conexión ──────────────────────────────────────────────────────

async def connect_tiktok() -> None:
    """Conecta al directo. No lanza excepción si falla."""
    log.info("Conectando al directo de TikTok: @%s", TIKTOK_USERNAME)
    try:
        await client.start()
    except Exception as exc:
        log.error("No se pudo conectar a TikTok Live: %s", exc)


async def disconnect_tiktok() -> None:
    """Desconecta del directo si está activo."""
    try:
        await client.disconnect()
        log.info("Desconectado de TikTok Live.")
    except Exception as exc:
        log.warning("Error al desconectar: %s", exc)
