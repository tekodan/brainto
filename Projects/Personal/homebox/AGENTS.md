# AGENTS.md — Proyecto `homebox`

> Documento de contexto para agentes de IA (y para humanos) que trabajen en este proyecto.
> Fecha de última actualización: 2025-12-13

## ⚠️ Nota importante: aclaración de alcance

El nombre de la carpeta es **`homebox`**, pero **la app "Homebox" (homebox.software) NO es una
herramienta de monitoreo de sistemas**. Es una app de *inventario doméstico* (registro de objetos,
cajas, ubicaciones, garantías).

Según lo conversado con el usuario (Ronin), el **objetivo real del proyecto es el monitoreo de
sistemas** (CPU, RAM, red, servicios, contenedores). El nombre "homebox" quedó como alias del
directorio; no debe confundirse con el producto homónimo al leer este repo.

Si en algún momento se quiere instalar Homebox (la app de inventario) de verdad, está disponible
en Docker y corre en un compose de un solo archivo; pero eso sería un proyecto separado.

## Objetivo del proyecto

Monitoreo de los sistemas del usuario:

- La máquina local (Omarchy/Linux): CPU, RAM, discos, red, contenedores Docker.
- Los servicios que ya corren en Docker en la máquina (stack "mercury-microservices":
  OpenSearch, MariaDB, Mailpit, buildkit, etc.).
- Opcionalmente, un celular Android conectado vía ADB (pendiente de confirmar por el usuario).

## Decisiones tomadas (2025-12-13)

1. **Se usará UN solo proyecto/deploy en la PC**, no dos proyectos separados (PC + celular).
   - El celular, si se quiere incluir, se conecta por ADB a la PC y es la PC quien monitorea.
   - Para ver los dashboards desde el celular basta con abrir la URL en el navegador.
2. **Herramienta propuesta: Netdata** (métricas en tiempo real, dashboard integrado,
   instalación vía Docker con un solo contenedor). Alternativa para futuro: Prometheus + Grafana
   si se necesitan múltiples servidores y histórico de largo plazo.
3. **ADB ya está instalado** (`/usr/bin/adb`); el daemon arranca automáticamente pero
   **no hay ningún dispositivo conectado todavía**.
4. Docker y Podman disponibles en el sistema; ya existe un stack de compose en marcha
   (mercury-microservices) — mantener la convención de un `docker-compose.yml` autocontenido.

## Estado actual

- Directorio `~/projects/personal/homebox`: **vacío** (este AGENTS.md es el primer archivo).
- Sin `docker-compose.yml` todavía.
- Sin decisiones aún sobre: ¿otros servidores a monitorear?, ¿incluir el celular Android?

## Plan de trabajo pendiente

1. [ ] Confirmar con el usuario:
   - ¿Solo esta PC o hay más máquinas/servidores a monitorear?
   - ¿Incluir el celular vía ADB? (modelo / versión de Android)
2. [ ] Crear `docker-compose.yml` con Netdata:
   ```yaml
   services:
     netdata:
       image: netdata/netdata
       container_name: netdata
       ports:
         - "19999:18999"   # verificar puerto del dashboard según versión
       volumes:
         - /proc:/host/proc:ro
         - /sys:/host/sys:ro
         - /var/run/docker.sock:/var/run/docker.sock:ro
       restart: unless-stopped
   ```
   (ajustar a la sintaxis actual de netdata/netdata; revisar docs oficiales antes de fijar puertos)
3. [ ] Verificar acceso al dashboard desde el navegador (local y, si se desea, desde el celular
     en la red local — requiere abrir el puerto en el firewall).
4. [ ] Si se incluye el celular: guía de conexión ADB (wireless debugging o USB) y captura de
     métricas del dispositivo.

## Convenciones para agentes

- Responder al usuario en **español** (rioplatense, informal como en las conversaciones actuales).
- No renombrar la carpeta ni el proyecto sin pedirle al usuario.
- Antes de fijar puertos/etiquetas de imágenes, verificar la documentación oficial vigente.
- Este archivo debe mantenerse actualizado cuando cambien las decisiones del proyecto.
```