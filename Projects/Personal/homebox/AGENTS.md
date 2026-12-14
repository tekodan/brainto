# AGENTS.md — Proyecto `homebox`

> Documento de contexto para agentes de IA (y para humanos) que trabajen en este proyecto.
> Fecha de última actualización: 2026-02-19

## ⚠️ Nota importante: aclaración de alcance

El nombre de la carpeta es **`homebox`**, y el proyecto real que inspiró el nombre es
**[PhoneBox](https://github.com/ersinkoc/phonebox)** (confirmado por el usuario, Ronin).

- **PhoneBox** (ersinkoc/phonebox, MIT): app Android que convierte un celular viejo en un
  panel de escritorio para la PC — stats de CPU/GPU/RAM/discos/red, controles touch, macros,
  sesiones de coding agents, etc. Funciona por **USB o Wi-Fi pairing**, sin root ni cloud.
  Desktop agent para Linux (.NET 10) con instalador `setup.sh`.
- **NO** es Homebox (homebox.software, la app de inventario doméstico) — no confundir.
- **NO** es el proyecto de monitoreo con Netdata que se había considerado antes
  (se descarta en favor de PhoneBox, que además da el dashboard en el celular directo).

## Objetivo del proyecto

Usar PhoneBox para monitorear y controlar la máquina local (Omarchy/Linux):

- Stats del PC (CPU, RAM, discos, red) en un Android viejo como panel de escritorio.
- Conexión por USB (ADB ya está instalado en el sistema, `/usr/bin/adb`) o Wi-Fi.
- Pendiente de confirmar: modelo/versión Android del celular y tipo de conexión (USB vs Wi-Fi).

## Decisiones tomadas

1. (2025-12-13) Un solo proyecto en la PC, no dos separados. El celular se conecta a la PC.
2. (2026-02-19) Herramienta confirmada: **PhoneBox**. Se descarta Netdata para este objetivo.
3. PhoneBox en Linux se instala con:
   `curl -fsSL https://raw.githubusercontent.com/ersinkoc/phonebox/main/setup.sh | bash`
   (descarga el release, verifica checksum, puede instalar la app Android por USB;
   settings en http://127.0.0.1:8765)

## Estado actual

- Directorio `~/legion/personal/homebox`: solo este AGENTS.md (vacío de código).
- PhoneBox NO instalado todavía en la PC.
- Pendiente de confirmar con el usuario:
  - Modelo / versión de Android del celular a usar.
  - Conexión USB o Wi-Fi.

## Convenciones para agentes

- Responder al usuario en **español** (rioplatense, informal como en las conversaciones actuales).
- No renombrar la carpeta ni el proyecto sin pedirle al usuario.
- Antes de fijar versiones/puertos, verificar la documentación oficial de PhoneBox vigente.
- Este archivo debe mantenerse actualizado cuando cambien las decisiones del proyecto.
