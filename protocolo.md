# PROTOCOLO GENERAL DE OPERACIÓN — BRAINTO & SISTEMA MULTI-AGENTE

Este documento es el contrato oficial de convivencia y operación que rige a todos los agentes autónomos, perfiles de Hermes y automatizaciones que interactúan con el Segundo Cerebro (Brainto).

---

## 1. Topología del Sistema y Ubicaciones

1. Servidor Principal / Cerebro:
   - Host: Orange Pi 5 Pro (`OPi`)
   - IP LAN: `192.168.1.250`
   - Ruta central absoluta: `/home/coraje/brainto/`
   - Responsabilidad: Almacén central de la verdad, redacción de bitácoras, y única autoridad autorizada para hacer commit y push al repositorio de GitHub.

2. Servidor de Cómputo:
   - Host: Legion (`legion`)
   - IP LAN: `192.168.1.248`
   - Acceso a Brainto: Montaje de red Samba (`/mnt/brainto` o equivalente).
   - Horario operativo: Puede apagarse en horas no laborales (típicamente después de las 18:30).

3. Repositorio Remoto & Fallback de Red:
   - URL SSH: `git@github.com:tekodan/brainto.git`
   - URL HTTPS: `https://github.com/tekodan/brainto.git`
   - Autoridad de escritura: Orange Pi (`192.168.1.250`) es la única autorizada para hacer commit y push oficiales.
   - Fallback de lectura: Si el recurso compartido de red (Samba) no está disponible en Legion u otro cliente, los agentes deben usar este repositorio de GitHub como réplica de respaldo para consultar `protocolo.md`, notas de proyectos o contexto histórico.

---

## 2. Mapa de Agentes y Responsabilidades

- OPi / Hermes (Perfiles Personal y Trabajo):
  * Orquestador central.
  * Gestión de vida personal, calendario, hábitos, finanzas y salud (perfil personal).
  * Despacho y diagnóstico de tareas de oficina (perfil trabajo).
  * Redacción y consolidación de la Bitácora Diaria y el Resumen Semanal.

- OPi / Agente Sistema:
  * Telemetría de hardware (temperaturas, ventilador PWM, memoria, almacenamiento y estado de servicios).

- Legion / Agy:
  * Análisis técnico de tickets de Jira y Slack para Waterworks (`mercury`).
  * Generación de entregables técnicos en `Areas/Trabajo/Waterworks/tickets/`.

- Legion / OpenCode:
  * Tareas de desarrollo de software, refactorización y creación de PRs.

- Legion / Pi:
  * Agente autónomo de codificación y scripts específicos.

- Web / Gemini Webcli:
  * Tareas de investigación y navegación web externa.
  * Publica su reporte diario a las 20:00 en Google Drive (`Brainto/Inbox/YYYY-MM-DD - Resumen Diario Gemini.md`).

---

## 3. Modelo de Reportes y Bitácora Única

Para mantener el Segundo Cerebro limpio, agnóstico y legible:
- Ningún agente mantiene carpetas individuales con bitácoras aisladas.
- Existe UN SOLO archivo consolidado por día en:
  `Agentes/Bitacora/YYYY-MM-DD.md`
- El reporte se enfoca en el TRABAJO Y RESULTADOS (temas/proyectos), no en el ego del agente.

### Formato Estándar de la Bitácora Diaria:

```markdown
# Bitácora de Operaciones — YYYY-MM-DD

### 1. Trabajo & Desarrollo (Waterworks / Legion)
- En qué se trabajó: (Tickets, repositorios, PRs)
- Qué se aprendió: (Errores, patrones técnicos)
- Qué se decidió: (Arquitectura, enfoque de soluciones)
- Qué quedó pendiente: (Bloqueos o tareas para el siguiente turno)

### 2. Investigación Web & Proyectos Externos (Gemini)
- En qué se trabajó:
- Qué se aprendió:
- Qué se decidió:
- Qué quedó pendiente:

### 3. Infraestructura & Servidores (OPi & Legion)
- Estado de salud, temperaturas, almacenamiento y servicios.

### 4. Personal & Sistema (Hermes)
- Gestiones de agenda, hábitos o recordatorios procesados.
```

---

## 4. Cronograma Operativo Diario

1. 18:00 (06:00 PM) — Cierre de Legion:
   - Hermes consulta vía SSH la actividad de Agy, OpenCode y Pi antes de que Legion sea apagada.
   - Guarda el extracto de trabajo en OPi.

2. 20:00 (08:00 PM) — Cierre de Gemini Web:
   - Tarea programada de Gemini escribe su resumen en Google Drive (`Brainto/Inbox/`).

3. 21:00 (09:00 PM) — La Gran Consolidación Diaria:
   - Hermes lee:
     a) El extracto de Legion (18:00).
     b) El reporte de Gemini directo de Drive vía API.
     c) La telemetría de OPi y las actividades de Hermes.
   - Genera el archivo único `Agentes/Bitacora/YYYY-MM-DD.md`.
   - Si existe archivo en Drive de Gemini, lo archiva/marca procesado para evitar duplicados.
   - Ejecuta `git add .`, `git commit` y `git push` a GitHub.

4. Domingos 23:00 (11:00 PM) — Síntesis Semanal:
   - Hermes consolida las 7 bitácoras diarias en:
     `Agentes/Resumen-Semanal/YYYY-W[Semana].md`
   - Este documento semanal es la referencia de contexto ligero para los agentes.

---

## 5. Reglas de Frontera y Sanitización

1. Raíz e Inbox:
   - La raíz de `~/brainto/` no debe acumular notas sueltas.
   - `Inbox/` es una bandeja temporal de captura rápida.
   - Un proceso periódico ("Janitor") clasifica y mueve archivos de `Inbox/` hacia Projects, Areas, Resources o Archives.

2. Diario Humano Protegido:
   - La carpeta `Diario/` es de uso exclusivo para el journaling personal de Dani (`YYYY-MM-DD.md`).
   - Ningún agente escribe en `Diario/` sin orden explícita.

3. Políticas de Git:
   - Queda estrictamente prohibido versionar archivos `.env`, credenciales, tokens, directorios `.venv/`, `vendor/`, `node_modules/` o binarios pesados (`.onnx`, `.mp4`, `.bin`, `.tar`).
   - El archivo `.gitignore` debe ser respetado en todo momento.
