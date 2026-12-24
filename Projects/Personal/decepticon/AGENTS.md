# Decepticon + AutoBot + OpenHack — Toolchain de Seguridad (OPi)

Stack de seguridad ofensiva/defensiva desplegado en el Orange Pi 5 Pro (diciembre 2026).
Operación técnica detallada en el skill Hermes `decepticon-hacking` (perfil thot). Este documento es la referencia de alto nivel y contrato de uso.

## Componentes

| Herramienta | Rol | Instalación | Estado |
|---|---|---|---|
| Decepticon 2.2.2 | Agente autónomo RED TEAM (recon, exploit, privesc, lateral, C2) | `~/.decepticon` (Docker Compose) + CLI `~/.local/bin/decepticon` | Operativo (sin LLM activo, ver bloqueo) |
| AutoBot 0.1.1 | Agente BLUE TEAM (defensa, investigación, sensor) | Dentro del contenedor `decepticon-langgraph` (paquete `bs-autobot`, modo Blue con `DECEPTICON_ENABLE_BLUE=1`) | Sensor permanente operativo |
| OpenHack 2.1.1 | Escáner de código + pentest web autorizado | Binario standalone `~/.local/bin/openhack`, dashboard `http://127.0.0.1:6969` | Instalado, sin configurar |

## Sensor Blue permanente (verificado)

Stack Compose aparte en `~/.decepticon/blue-sensor` (fuente: BitterSecurity/AutoBot `examples/local-sensor`, clon en `~/repos/AutoBot`). Proyecto Compose: `decepticon-blue-sensor`.

- Qué hace: proxy inverso que registra TODO el HTTP (headers, bodies, digests SHA-256) → Fluent Bit → receptor SQLite → monitor con reglas de detección (traversal, SQLi, command injection, JNDI...) y agente Blue residente.
- Target actual: dashboard de Decepticon (127.0.0.1:3000).
- Puertos en host (solo loopback): proxy **18080**, receiver 18081, collector 18083, monitor 18085.
- Reglas editables: `~/.decepticon/blue-sensor/rules/sample-web-rules.jsonl` (formato Sigma-ish con `re:` regex, campos OCSF).
- Arranque: `cd ~/.decepticon/blue-sensor && BLUE_TARGET_UPSTREAM=127.0.0.1:3000 BLUE_HOST_GATEWAY_IP=172.17.0.1 docker compose -f compose.runtime.yaml -f compose.rules.yaml -p decepticon-blue-sensor up -d`
- **Regla de visibilidad:** el puerto original del target BYPASEA el sensor. Para vigilar de verdad, todo el tráfico debe ir por `http://127.0.0.1:18080`.
- Demo verificado: 3 probes de ataque (traversal, SQLi, command injection) por el proxy → 2 incidentes abiertos en el monitor con evidencia (request_id, event_seq, surface). Sin necesidad de LLM.

## Bloqueo LLM (pendiente de decisión de Dani)

La cuenta OpenRouter en uso exige ZDR + guardrails del workspace default → OpenRouter rechaza TODOS los modelos (`model-ignored-by-guardrail` + `zdr-violation-by-account`). Esto bloquea:

- Operaciones Red de Decepticon (25+ roles de agentes).
- AI watch del sensor (el análisis IA de incidentes queda `pending`; las reglas siguen funcionando).
- Configuración de OpenHack.

Opciones: (a) relajar ZDR/guardrails en OpenRouter — riesgo de privacidad real para un activista; (b) Ollama local — privacidad total, 4–8 GB RAM, calidad menor; (c) key directa de otro proveedor (Anthropic/DeepSeek/Gemini). La key de inferencia `decepticon-local` (límite $5) ya está lista en `~/.decepticon/.env` para cuando se desbloquee.

## Límites del host

- 7.7 GB RAM + 7.9 GB swap. Stack de gestión caliente ~2.7 GB; con engagement real ~3.5–4 GB (va a swap pero funciona). Sensor: solo ~70 MB.
- Reglas: UNA operación pesada por vez (BloodHound/Ghidra/Sliver son JVMs on-demand); no dejar Red 24/7 junto al pipeline Baudi (timer 12:00). El sensor Blue SÍ queda permanente.

## Seguridad y fronteras (obligatorio para cualquier agente)

1. **Autorización escrita** del dueño del target antes de cualquier operación ofensiva. Los engagement de Decepticon y OpenHack registran autorización; sin ella, no se opera.
2. El contenedor CLI monta el docker.sock del host (diseño single-user OSS). Todo bind a loopback; nunca exponer puertos del stack a la LAN.
3. Credenciales viven solo en `~/.decepticon/.env` (chmod 600). **Prohibido** copiarlas a Brainto, logs, prompts o reportes (protocolo §5.3).
4. Blue es observación: reporta, no bloquea tráfico ni modifica el target (fase actual del proyecto AutoBot).
5. Actualizar Decepticon (`install.sh` de nuevo) REAPLICA el parche `BLUE_SENSOR_COMPOSE_FILE` en el servicio `cli` de `~/.decepticon/docker-compose.yml`.

## Referencias

- Skill operativo: `decepticon-hacking` (Hermes perfil thot).
- Docs: Decepticon `docs/features/blue-cell.md` + `docs/offensive-vaccine.md`; AutoBot `examples/local-sensor/README.md`.
- Bitácora de instalación: sesión Hermes del 2026-12-24.
