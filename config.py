"""
config.py — Configuración centralizada del backend.

Lee variables de entorno con valores por defecto seguros.
Importar este módulo en el resto de los módulos del backend.
"""

import os

# ── Conexión TikTok ──────────────────────────────────────────────
TIKTOK_USERNAME: str = os.environ.get("TIKTOK_USERNAME", "dav_santy")

# ── Servidor WebSocket ───────────────────────────────────────────
WS_HOST: str = os.environ.get("WS_HOST", "0.0.0.0")
WS_PORT: int = int(os.environ.get("WS_PORT", 8765))

# ── Cooldowns (segundos) ─────────────────────────────────────────
# Tiempo mínimo entre disparos del mismo usuario por comentario con emoji
EMOJI_COOLDOWN_S: int = 8

# Tiempo mínimo entre disparos del mismo usuario por follow
# (evita que un usuario que ya siguió dispare más de una vez)
FOLLOW_COOLDOWN_S: int = 300   # 5 min — prácticamente una sola vez por ronda

# ── Catálogo de emojis → ataque ──────────────────────────────────
# Formato: "emoji": ("gift_name_frontend", extra_seconds)
# El gift_name_frontend debe coincidir con los casos de attacks.js
EMOJI_CATALOG: dict[str, tuple[str, int]] = {
    # ── Proyectil básico ─────────────────────────────────────────
    "🌹": ("Rose",           0),
    "❤️": ("Rose",           0),
    "🧡": ("Rose",           0),
    "💛": ("Rose",           0),
    "💙": ("Rose",           0),
    "💜": ("Rose",           0),
    "🖤": ("Rose",           0),
    "🤍": ("Rose",           0),
    "😍": ("Rose",           0),
    "🥰": ("Rose",           0),
    "😘": ("Rose",           0),
    "👏": ("Rose",           0),
    "👊": ("Rose",           0),
    "🏹": ("Rose",           0),
    "⭐": ("Rose",           0),
    "✨": ("Rose",           0),
    "💫": ("Rose",           0),
    "🌟": ("Rose",           0),
    # ── Bomba rodante ─────────────────────────────────────────────
    "🔥": ("Doughnut",       0),
    "💥": ("Doughnut",       0),
    "🍩": ("Doughnut",       0),
    "💣": ("Doughnut",       0),
    "😈": ("Doughnut",       0),
    "👿": ("Doughnut",       0),
    "😡": ("Doughnut",       0),
    "🤬": ("Doughnut",       0),
    "💢": ("Doughnut",       0),
    "⚠️": ("Doughnut",       0),
    # ── Ráfaga ×3 ─────────────────────────────────────────────────
    "🍦": ("Ice Cream Cone", 0),
    "🎯": ("Ice Cream Cone", 0),
    "🌌": ("Ice Cream Cone", 0),
    "🚀": ("Ice Cream Cone", 0),
    "⚡": ("Ice Cream Cone", 0),
    "🤯": ("Ice Cream Cone", 0),
    "🎉": ("Ice Cream Cone", 0),
    "🎊": ("Ice Cream Cone", 0),
    "🏆": ("Ice Cream Cone", 0),
    "👑": ("Ice Cream Cone", 0),
    # ── Tiempo extra ─────────────────────────────────────────────
    "⏱️": ("add_time",       15),
    "💚": ("add_time",       15),
    "👍": ("add_time",       10),
    "🙏": ("add_time",       10),
    "🤝": ("add_time",       10),
    "💪": ("add_time",       10),
}

# ── Follow → ataque ──────────────────────────────────────────────
# Cuando alguien sigue al canal dispara esto
FOLLOW_GIFT: str = "Galaxy"   # rayo orbital + meteoro como recompensa
FOLLOW_EXTRA_SECONDS: int = 0
