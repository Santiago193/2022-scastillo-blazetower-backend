# 🔥 Blaze Tower — Backend

Servidor Python que escucha eventos de TikTok Live y los transmite al frontend vía WebSocket.

**Deploy:** Render → `2022-scastillo-blazetower-backend`

---

## Tecnologías

| Librería | Uso |
|---|---|
| [TikTokLive](https://github.com/isaackogan/TikTokLive) | Conexión a TikTok Live, eventos de comentarios y follows |
| [websockets](https://websockets.readthedocs.io/) | Servidor WebSocket multi-cliente |
| asyncio | Concurrencia — TikTok y WebSocket corren en paralelo |

---

## Archivos

| Archivo | Descripción |
|---|---|
| `main.py` | Punto de entrada. Arranca WS y TikTok en paralelo con `asyncio.gather` |
| `config.py` | Variables de entorno: usuario, puerto, catálogo de emojis, cooldowns |
| `ws_server.py` | Servidor WebSocket multi-cliente. Expone `broadcast(payload)` |
| `tiktok_client.py` | Handlers de `CommentEvent` y `FollowEvent`. Aplica cooldowns |
| `avatar.py` | Descarga avatar del usuario TikTok y lo convierte a base64 |
| `simulador_eventos.py` | Servidor WS local sin TikTok para pruebas (menú interactivo) |
| `requirements.txt` | Dependencias Python |

---

## Flujo de datos

```
TikTok Live
    │
    ├─ CommentEvent (emoji detectado)
    └─ FollowEvent
           │
           ▼
    tiktok_client.py
    (cooldown, avatar)
           │
           ▼
    ws_server.broadcast()
           │
           ▼
    Navegador (frontend)
    window.Game.triggerAttack()
```

---

## Disparadores

| Evento TikTok | Condición | Ataque |
|---|---|---|
| Comentario | Contiene emoji del catálogo | Según emoji (básico / bomba / ráfaga / +tiempo) |
| Follow | Nuevo seguidor | 🌌 Galaxia — rayo orbital + meteoro |

**Cooldowns:**
- Comentario: 8 segundos por usuario
- Follow: 5 minutos por usuario (prácticamente una vez por ronda)

---

## Instalación local

```powershell
cd tiktok-tower-destroy-free
pip install -r backend\requirements.txt
```

---

## Ejecución local

**Backend real (requiere estar en TikTok Live):**
```powershell
python -m backend.main
```

**Simulador (sin TikTok):**
```powershell
python -m backend.simulador_eventos
```

---

## Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `TIKTOK_USERNAME` | `dav_santy` | Usuario de TikTok sin @ |
| `WS_HOST` | `0.0.0.0` | Host del servidor WebSocket |
| `WS_PORT` | `8765` | Puerto del servidor WebSocket |

---

## Deploy en Render

1. **New Web Service** → conecta el repositorio de GitHub
2. Configuración:
   - **Root Directory:** `tiktok-tower-destroy-free`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r backend/requirements.txt`
   - **Start Command:** `python -m backend.main`
3. Variables de entorno:
   - `TIKTOK_USERNAME` = `dav_santy`
   - `WS_HOST` = `0.0.0.0`
   - `WS_PORT` = `10000` *(Render asigna el puerto — ver nota abajo)*
4. Nombre: `2022-scastillo-blazetower-backend`

> **Nota de puerto en Render:** Render asigna el puerto vía la variable `PORT`.  
> Agrega esto al inicio de `main.py` si Render no conecta:
> ```python
> import os
> os.environ.setdefault("WS_PORT", os.environ.get("PORT", "8765"))
> ```

---

## Payload WebSocket

Estructura JSON que el backend envía al frontend:

```json
{
  "type":          "GIFT_EVENT",
  "gift_name":     "Rose",
  "action":        "rose",
  "extra_seconds": 0,
  "user":          "usuario_tiktok",
  "nickname":      "NombreVisible",
  "count":         1,
  "avatar_b64":    "data:image/jpeg;base64,...",
  "timestamp":     1700000000
}
```
