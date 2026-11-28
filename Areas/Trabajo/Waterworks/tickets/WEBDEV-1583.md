# Análisis WEBDEV-1583

*Generado: 2026-11-25 23:34*

Análisis completo de **WEBDEV-1583** (*Update Geo-IP routing for the French storeview*) guardado en [WEBDEV-1583.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1583.md).

### Resumen Ejecutivo

- **Estado**: `To Do` | **Tipo**: `Bug` | **Prioridad**: `Medium` | **Asignado**: Daniel Alvarez | **Dificultad estimada**: **Baja**
- **Contexto**: La lógica actual de Geo-IP en `frontend` fue implementada en **WEBDEV-1453** (commit `3e4a7176`) usando el header `cf-ipcountry` de Cloudflare.

### Causa Raíz (2 brechas respecto a lo solicitado)
1. **Otros países de la UE caen a `us_en`**: En [storeConfig.js](file:///home/coraje/legion_code/mercury/frontend/lib/storeConfig.js#L26-L30), `GEO_COUNTRY_TO_STORE` solo mapea `'FR'`, `'MC'` → `'fr_fr'` y `'GB'` → `'uk_en'`. Cualquier otro país de la UE en rutas sin prefijo de tienda cae al fallback `DEFAULT_STORE` (`'us_en'`).
2. **Tráfico desde Inglaterra (`GB`) entrando a `/fr_fr` o `/fr_en` no se redirige**: En [proxy.js](file:///home/coraje/legion_code/mercury/frontend/proxy.js#L381-L401), `resolveInitialStore()` solo se ejecuta cuando `!isStoreSupported` (rutas sin prefijo de store). Quien entra directamente a `/fr_fr` o `/fr_en` desde `GB` no es redirigido a `/uk_en`.

### Solución Recomendada
- **Repositorio único afectado**: `frontend` (no requiere cambios en Gateway, microservicios ni Magento, ni `make regenerate`).
- En [storeConfig.js](file:///home/coraje/legion_code/mercury/frontend/lib/storeConfig.js): ampliar `GEO_COUNTRY_TO_STORE` con todos los códigos ISO de la UE hacia `'fr_fr'` y agregar un helper que determine la redirección a `'uk_en'` cuando `explicitStore` sea `'fr_fr'` o `'fr_en'`, `cf-ipcountry === 'GB'` y no sea un crawler (`BOT_UA_PATTERN`).
- En [proxy.js](file:///home/coraje/legion_code/mercury/frontend/proxy.js): aplicar ese redirect `302` (preservando path y query params) antes de procesar rewrites/App Router para `/fr_fr` y `/fr_en`.

### Puntos a confirmar con PM antes de implementar
1. Si "England" equivale a todo `GB` (`cf-ipcountry: GB` cubre todo el Reino Unido) o si requiere distinguir región.
2. Si "all other EU countries" incluye únicamente los 27 estados miembros de la UE o también EEE/Suiza/territorios GDPR (`IS`, `LI`, `NO`, `CH`, etc., ya presentes en `EU_REGION_COUNTRIES`).
3. Si un usuario en `GB` que cambie manualmente al storefront francés desde el selector de tienda debe ser redirigido igualmente a `/uk_en` o conservar su elección.
