"""
simulador_eventos.py  —  Simulador WebSocket para TikTok Tower Destroy
=======================================================================
Levanta un servidor en ws://localhost:8765 que imita la estructura de
mensajes del backend real, permitiendo probar el juego web sin TikTok Live.

Ahora los disparadores son comentarios con emojis y nuevos seguidores.

Uso:
    pip install websockets
    python simulador_eventos.py

Controles:
    [1] 🌹 Rosa       (comentario con 🌹)
    [2] 🔥 Dona       (comentario con 🔥)
    [3] 🍦 Helado     (comentario con 🍦)
    [4] 🌌 Galaxia    (comentario con 🌌)
    [5] ❤️  Follow    (nuevo seguidor → ráfaga triple)
    [6] 💚 +Tiempo    (comentario con 💚 → +15s)
    [7] 🌹×5 Racha de comentarios rápidos
    [8] 💥 Caos: 15 comentarios en 4 segundos
    [q] Salir
"""

import asyncio
import base64
import json
import random
import sys
import time

try:
    from websockets.asyncio.server import serve as ws_serve
except ImportError:
    from websockets import serve as ws_serve

# ─────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────
HOST = "0.0.0.0"
PORT = 8765

# ─────────────────────────────────────────────
# USUARIOS FICTICIOS
# ─────────────────────────────────────────────
_USER_COLORS = {
    "analaria":   ("#e040fb", "#ffffff"),
    "carlos_dev": ("#00bcd4", "#ffffff"),
    "sofigamer":  ("#ff5722", "#ffffff"),
    "mateoec":    ("#4caf50", "#ffffff"),
}

USERS = [
    {"username": "analaria",   "nickname": "Analaria"},
    {"username": "carlos_dev", "nickname": "Carlos_Dev"},
    {"username": "sofigamer",  "nickname": "SofiGamer"},
    {"username": "mateoec",    "nickname": "MateoEC"},
]


def _make_svg_avatar(username: str, nickname: str) -> str:
    bg_color, text_color = _USER_COLORS.get(username, ("#7c4dff", "#ffffff"))
    initial = nickname[0].upper()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">
  <circle cx="40" cy="40" r="40" fill="{bg_color}"/>
  <text x="40" y="40" dy="0.35em"
        font-family="Arial, sans-serif" font-size="36" font-weight="bold"
        fill="{text_color}" text-anchor="middle">{initial}</text>
</svg>"""
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


_AVATAR_CACHE: dict[str, str] = {
    u["username"]: _make_svg_avatar(u["username"], u["nickname"])
    for u in USERS
}

# ─────────────────────────────────────────────
# MAPA DE ACCIONES
# (gift_name que entiende attacks.js, extra_seconds, emoji/fuente)
# ─────────────────────────────────────────────
ACTIONS = {
    "rose":      ("Rose",           0, "🌹"),
    "doughnut":  ("Doughnut",       0, "🔥"),
    "icecream":  ("Ice Cream Cone", 0, "🍦"),
    "galaxy":    ("Galaxy",         0, "🌌"),
    "follow":    ("Galaxy",         0, "❤️ follow"),
    "add_time":  ("add_time",      15, "💚"),
}

ACTION_KEYS = ["rose", "doughnut", "icecream", "galaxy"]

# ─────────────────────────────────────────────
# ESTADO DEL SERVIDOR
# ─────────────────────────────────────────────
connected_clients: set = set()


# ─────────────────────────────────────────────
# PAYLOAD
# ─────────────────────────────────────────────
def build_payload(action_key: str, user: dict) -> dict:
    username  = user["username"]
    nickname  = user["nickname"]
    avatar_b64 = _AVATAR_CACHE.get(username, "")
    gift_name, extra_seconds, source = ACTIONS[action_key]

    return {
        "type":          "GIFT_EVENT",
        "gift_name":     gift_name,
        "action":        "add_time" if gift_name == "add_time" else gift_name.lower().replace(" ", "_"),
        "extra_seconds": extra_seconds,
        "user":          username,
        "nickname":      nickname,
        "count":         1,
        "avatar_b64":    avatar_b64,
        "timestamp":     int(time.time()),
        # Campo informativo (no lo usa el frontend)
        "_source":       source,
    }


# ─────────────────────────────────────────────
# BROADCAST
# ─────────────────────────────────────────────
async def broadcast(payload: dict) -> None:
    if not connected_clients:
        print("  ⚠  Sin clientes conectados — abre index.html en el navegador.")
        return
    message = json.dumps(payload, ensure_ascii=False)
    results = await asyncio.gather(
        *[client.send(message) for client in list(connected_clients)],
        return_exceptions=True,
    )
    for r in results:
        if isinstance(r, Exception):
            print(f"  ✗  Error enviando a un cliente: {r}")


# ─────────────────────────────────────────────
# MANEJADOR WEBSOCKET
# ─────────────────────────────────────────────
async def ws_handler(websocket) -> None:
    connected_clients.add(websocket)
    try:
        addr = websocket.remote_address
    except Exception:
        addr = "desconocido"
    print(f"\n  🟢  Cliente conectado: {addr}  ({len(connected_clients)} total)")
    try:
        async for _ in websocket:
            pass
    except Exception:
        pass
    finally:
        connected_clients.discard(websocket)
        print(f"  🔴  Cliente desconectado: {addr}  ({len(connected_clients)} restantes)")


# ─────────────────────────────────────────────
# ACCIONES DEL MENÚ
# ─────────────────────────────────────────────
def _random_user() -> dict:
    return random.choice(USERS)


async def send_action(action_key: str) -> None:
    user    = _random_user()
    payload = build_payload(action_key, user)
    _, _, source = ACTIONS[action_key]
    print(f"  {source}  Enviando '{action_key}' de @{user['nickname']}")
    await broadcast(payload)


async def action_streak() -> None:
    """5 comentarios 🌹 rápidos del mismo usuario."""
    user = _random_user()
    print(f"  🌹🌹🌹  Racha × 5 comentarios de @{user['nickname']}")
    for i in range(5):
        payload = build_payload("rose", user)
        await broadcast(payload)
        if i < 4:
            await asyncio.sleep(0.35)


async def action_chaos() -> None:
    """15 comentarios/follows aleatorios en 4 segundos."""
    print("  💥  MODO CAOS: 15 eventos en 4 s…")
    total  = 15
    delay  = 4.0 / total
    keys   = ACTION_KEYS + ["follow"]
    for i in range(total):
        key  = random.choice(keys)
        user = _random_user()
        payload = build_payload(key, user)
        _, _, source = ACTIONS[key]
        print(f"    [{i+1:02d}/15] {source} → @{user['nickname']}")
        await broadcast(payload)
        await asyncio.sleep(delay)
    print("  ✅  Caos terminado.")


async def action_fever() -> None:
    """8 comentarios rápidos para activar Modo Fiebre ×2."""
    print("  🔥  Simulando 8 comentarios rápidos para FIEBRE ×2…")
    keys = ["rose", "doughnut", "icecream"]
    for i in range(8):
        key  = random.choice(keys)
        user = _random_user()
        payload = build_payload(key, user)
        _, _, source = ACTIONS[key]
        print(f"    [{i+1}/8] {source} → @{user['nickname']}")
        await broadcast(payload)
        await asyncio.sleep(0.3)
    print("  🔥  ¡Fiebre debería activarse!")


# ─────────────────────────────────────────────
# MENÚ INTERACTIVO
# ─────────────────────────────────────────────
MENU = """
╔══════════════════════════════════════════════════════╗
║       🎮  Simulador  ws://localhost:8765              ║
╠══════════════════════════════════════════════════════╣
║  Comentarios con emoji:                              ║
║  [1] 🌹 Rosa          → proyectil básico             ║
║  [2] 🔥 Dona          → bomba rodante                ║
║  [3] 🍦 Helado        → ráfaga ×3                   ║
║  [4] 🌌 Galaxia       → rayo orbital                 ║
║  ──────────────────────────────────────────────────  ║
║  Seguidor nuevo:                                     ║
║  [5] ❤️  Follow       → ráfaga triple (recompensa)   ║
║  ──────────────────────────────────────────────────  ║
║  Tiempo extra:                                       ║
║  [6] 💚 +15s          → comentario con 💚            ║
║  ──────────────────────────────────────────────────  ║
║  Combos:                                             ║
║  [7] 🌹×5 Racha de comentarios rápidos               ║
║  [8] 💥 Caos: 15 eventos en 4 segundos               ║
║  [f] 🔥 Simular 8 eventos rápidos (Fiebre ×2)        ║
║  [q] Salir                                           ║
╚══════════════════════════════════════════════════════╝
Tecla + Enter: """


def _read_input() -> str:
    try:
        return input(MENU).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return "q"


async def menu_loop() -> None:
    loop = asyncio.get_event_loop()
    print("\n  Servidor listo. Abre index.html en el navegador y elige una opción.")

    while True:
        key = await loop.run_in_executor(None, _read_input)

        if   key == "1": await send_action("rose")
        elif key == "2": await send_action("doughnut")
        elif key == "3": await send_action("icecream")
        elif key == "4": await send_action("galaxy")
        elif key == "5": await send_action("follow")
        elif key == "6": await send_action("add_time")
        elif key == "7": await action_streak()
        elif key == "8": await action_chaos()
        elif key == "f": await action_fever()
        elif key == "q":
            print("\n  👋  Cerrando servidor… hasta pronto.")
            if connected_clients:
                await asyncio.gather(
                    *[c.close() for c in list(connected_clients)],
                    return_exceptions=True,
                )
            asyncio.get_event_loop().stop()
            return
        else:
            print(f"  ❓  Tecla '{key}' no reconocida.")


# ─────────────────────────────────────────────
# PUNTO DE ENTRADA
# ─────────────────────────────────────────────
async def main() -> None:
    print(f"""
╔══════════════════════════════════════════════════════╗
║   TikTok Tower Destroy — Simulador de Eventos        ║
║   Disparadores: emojis en comentarios + follows      ║
║   WebSocket en  ws://{HOST}:{PORT}               ║
╚══════════════════════════════════════════════════════╝""")

    async with ws_serve(ws_handler, HOST, PORT) as server:
        print(f"  ✅  Servidor WebSocket activo en ws://{HOST}:{PORT}")
        await menu_loop()

    print("  🛑  Servidor detenido.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n  Interrumpido con Ctrl+C. Adiós.")
        sys.exit(0)
