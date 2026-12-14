# AGENTS.md — Proyecto `homebox`

> Documento de contexto para agentes de IA (y para humanos) que trabajen en este proyecto.
> Fecha de última actualización: 2026-02-19

## ⚠️ Nota importante: aclaración de alcance

El nombre de la carpeta es **`homebox`**, y el proyecto real es
**[PhoneBox](https://github.com/ersinkoc/phonebox)** (confirmado por el usuario, Ronin).

- **PhoneBox** (ersinkoc/phonebox, MIT): app Android + desktop agent (.NET 10) que convierte un
  Android viejo en un panel de monitoreo/control de la PC. Stats de CPU/GPU/RAM/discos/red,
  widgets Docker/Podman, control touch, macros. Conexión **USB o Wi-Fi** (con soporte Tailscale),
  sin root ni cloud.
- **NO** es Homebox (homebox.software, la app de inventario doméstico) — no confundir.
- **NO** es el proyecto de monitoreo con Netdata/Docker que se había considerado en la versión
  anterior de este archivo (se descartó en favor de PhoneBox).

## Objetivo del proyecto

Usar PhoneBox para monitorear **tres máquinas**:

| Máquina | Qué es | Acceso |
|---|---|---|
| **opi** | Orange Pi 5 Pro, aarch64, Armbian (glibc) — donde corre este agente | 192.168.1.250 LAN + Tailscale (`orangepi5pro`) |
| **colossus** | servidor externo | SSH por IP pública / Tailscale (`colossus`, 100.66.199.56) |
| **legion** | portátil personal del usuario | 192.168.1.248 LAN (el usuario aclaró que NO está en Tailscale, al 2026-02-19; el `legion-1` del tailnet está offline) |

Modelo de PhoneBox: el **agent se instala en cada máquina** monitorizada (mide su propio host) y
el celular tiene **una sola app** con las PCs emparejadas; el widget **"Computers"** permite
saltar entre ellas (o se usan páginas por servidor).

- **Opi**: build Linux **ARM64** de PhoneBox (glibc, compatible con Armbian).
- **Colossus**: emparejamiento del celu vía **Tailscale** (PhoneBox documenta setup con Tailscale).
- El usuario ya tiene Tailscale en su tailnet con Androids (`aquiles`, `daniels-tab-s10`),
  pendiente de cuál será el panel.

## Decisiones tomadas

1. (2025-12-13) Un solo proyecto en la PC; el celular se conecta a las PCs.
2. (2026-02-19) Herramienta confirmada: **PhoneBox**. Se descarta Netdata.
3. (2026-02-19) Agent en las **tres** máquinas (opi, colossus, legion); celu empareja las tres.
4. PhoneBox en Linux se instala con:
   `curl -fsSL https://raw.githubusercontent.com/ersinkoc/phonebox/main/setup.sh | bash`
   (descarga el release, verifica checksum, puede instalar la app Android por USB;
   settings en http://127.0.0.1:8765)

## Estado actual

- Directorio `~/legion/personal/homebox`: solo este AGENTS.md (vacío de código).
- PhoneBox NO instalado todavía en ninguna máquina.
- Pendiente de confirmar con el usuario:
  - Qué Android será el panel (¿`aquiles`? ¿`daniels-tab-s10`? ¿otro?).
  - Qué OS tiene Legion.

## Plan de trabajo

1. [ ] Instalar el agent en **opi** (esta máquina, ARM64) y probar.
2. [ ] Instalar el agent en **colossus** (vía SSH) y emparejar por Tailscale.
3. [ ] Instalar el agent en **legion** cuando esté prendido.
4. [ ] Emparejar el celular con las tres máquinas y armar las páginas del panel.

## Convenciones para agentes

- Responder al usuario en **español** (rioplatense, informal como en las conversaciones actuales).
- No renombrar la carpeta ni el proyecto sin pedirle al usuario.
- Antes de fijar versiones/puertos, verificar la documentación oficial de PhoneBox vigente.
- Este archivo debe mantenerse actualizado cuando cambien las decisiones del proyecto.
