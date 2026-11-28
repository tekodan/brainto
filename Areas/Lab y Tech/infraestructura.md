# Área: Homelab e Infraestructura

Sistema local 24/7 de Dani. Construido en torno a la Orange Pi 5 Pro como núcleo,
con un nodo remoto x86 para carga pesada y un PC personal que se activa bajo demanda.

> **Estado de verificación (26/11/2026):**
> - ✅ Datos locales de este host (`orangepi5pro`) verificados en vivo.
> - ⚠️ Datos del nodo remoto (Legión) y "Legión Cero" = **por confirmar con Dani**.
> - ❌ Tareas/pendientes marcadas así.

---

## Topología

```
                  ┌─────────────────────── Tailscale ─-----------------┐
                  │                                                    │
   LAN 192.168.1.0/24 (Gigabit)                              100.x.x.x (solo fuera de casa)
                  │                                                    │
   ┌──────────────┴──────────┐              ┌─────────────────────────┴───────────────┐
   │  Orange Pi 5 Pro         │              │  Servidor remoto "Legión" (x86)           │
   │  (núcleo 24/7)           │              │  = 192.168.1.248  ·  tailscale 100.118.172.23
   │  192.168.1.250           │◀────────────▶│  Baudi (llama-server) en :11434           │
   │  tailscale 100.126.23.34 │   LAN        │  git mirror de ~/code/ (legion_code)      │
   └──────────────────────────┘              └───────────────────────────────────────────┘
                  │
   ┌──────────────┴──────────┐
   │  PC Personal (x86)       │  Nodo de potencia on-demand via Wake-on-LAN
   │  (se apaga la mayor parte)│
   └──────────────────────────┘
```

| Nodo | Rol | Ubicación (IP) | Notas |
|------|-----|----------------|-------|
| **Orange Pi 5 Pro** (núcleo) | Servidor 24/7, LLM local NPU | LAN `192.168.1.250` · tailscale `100.126.23.34` | Verificado ✅ |
| **Legión** (x86) | Computo pesado, Baudi, repo | LAN `192.168.1.248` · tailscale `100.118.172.23` | ⚠️ confirmar con Dani |
| **PC Personal** | Wake-on-LAN bajo demanda | LAN (? ) | Modelo energía `on`: por confirmar |
| **"Legión Cero"** | ? | ? | ❌ **No está documentado. Dani, ¿qué es / para qué?** |

---

## Nodo núcleo: Orange Pi 5 Pro (este host)

Verificado el 26/11/2026.

- **Equipo:** Orange Pi 5 Pro, SoC RK3588, 8 GB RAM, `aarch64`. Hostname `orangepi5pro`.
- **Kernel:** `6.1.172-vendor-rk35xx` (dominio RKNPU2).
- **Red:** `192.168.1.250` /24 · tailscale `100.126.23.34`/32 · docker `172.17.0.1`.
- **Alimentación / energia:** vía **adaptador Ugreen 200W** enchufado a la **UPS Powest 600W** (respaldo de batería). Ver sección *Energía y protección eléctrica* abajo. Siempre ON.

### LLM local (RKLLama) — verificado ✅
- Servidor **rkllama** corriendo: `127.0.0.1:8080` (`rkllama.service`, systemd user).
- **Modelos disponibles** (`~/rkllama/models`):
  - `qwen3.5-2b` (endpoint OpenAI en `/v1/chat/completions`).
  - `qwen3.5-4b` (Instruct-MTP). Para flujos agentic se limita a **65k contexto** (cache KV 4-bit: `-ctk q4_0 -ctv q4_0 -c 65536`) por los ~7.7 GB de RAM.
- **Regla de contexto:** locales → max 65k (evita crash por RAM). Cloud (Gemini) → sin límite artificial.
- **Config:** `~/rkllama/config/default.ini` → override con `~/rkllama/config/rkllama.ini` (actualmente inexistente).

### Servicios locales
| Servicio | Puerto | Estado | Donde |
|----------|--------|--------|-------|
| rkllama (NPU LLM) | `8080` | ✅ activo | systemd user, `127.0.0.1:8080` |
| Docker + Jellyfin | ? (container) | ✅ docker corriendo | `docker ps` |
| Cloudflare Tunnel | ? | ❌ no detectado | por reconstruir |
| App de Aseo | `8090` (antes) | ❌ NO escuchando | `Aseo_form.py` — por reactivar |
| Tareas/Habitos (SQLite) | local | ✅ | `~/.hermes/data/*.db` |

### Mantenimiento del nodo
- **Ventilador:** `/usr/local/bin/opi-fan-control.sh` (daemon, zona térmica `thermal_zone0`).
  - PWM en `/sys/class/hwmon/hwmon8/pwm1` (rango 0-255).
- **Swap:** 7.9 GB instalados (ayuda en picos de RAM).

---

## Nodo remoto: Legión (x86) — ⚠️ por confirmar

*(Datos desde memoria de Hermes; Dani, corrígeme lo que esté mal.)*

- Servidor x86 para carga pesada y repo compartido.
- LAN `192.168.1.248` · Tailscale `100.118.172.23`.
- Corre **Baudi** (llama-server) en `:11434` — modelo secundario del fallback de Hermes.
- Git mirror del código de Dani: `/home/ronin/code/` espejado en `~/legion_code/` del host local.
- Stack IA: `baudi:latest` @ `100.118.172.23:11434/v1`.

---

## Redes: local vs Tailscale

- Todo el laboratorio vive en la LAN `192.168.1.0/24` (Gigabit local).
- **Por defecto usar siempre la IP de la LAN** para evitar el cuello de botella de DERP de Tailscale (~10 Mbps).
- **Tailscale solo para acceso cuando se está fuera de casa.**
- Tailscale (OpenVPN) habilitado en este host como cliente.

---

## Energía y protección eléctrica (UPS / AVR)

Registrado 28/11/2026 (instalación hecha por Dani).

**UPS 250W (escritorio):**
- **Monitor** → conectado a esta UPS (marca por confirmar).
- **PC personal** → conectado a **AVR** (regulador de voltaje), no a UPS.

**UPS Powest 600W (homelab / red):**
- **Prusa MK3S Plus** → directa a la UPS.
- **Adaptador Ugreen 200W** → conectado a la UPS; de él se alimentan:
  - **Switch Gigabit** (LAN `192.168.1.0/24`)
  - **Orange Pi 5 Pro** (núcleo 24/7)
  - **Router Cudy AX3000** (travel router)

> Con esto el núcleo 24/7 (OPi + router + switch) queda con respaldo de batería ante cortes de luz, y la Prusa protegida.

---

## Pendientes / Tareas

- ❌ Documentar **"Legión Cero"**: ¿qué es, dónde está, para qué sirve?
- ❌ Confirmar datos exactos del nodo remoto (IPs, puertos, qué corre).
- ❌ Reactivar y documentar `Aseo_form.py` en `:8090` + túnel Cloudflare.
- ❌ Registrar modelo de energía / wake-on-LAN del PC personal.
- ⏳ Consolidar este doc con `ai_stack.md` y `Homelab_Solar.md` que hoy están duplicados.
