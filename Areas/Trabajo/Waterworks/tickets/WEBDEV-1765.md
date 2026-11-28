# Análisis WEBDEV-1765

*Generado: 2026-11-25 23:39*

Se ha analizado el ticket **WEBDEV-1765** (*Address not validating when selected at checkout*) y se generó el reporte completo en [WEBDEV-1765.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1765.md).

### Resumen Ejecutivo

- **Estado en Jira**: `To Do` | **Prioridad**: `Medium` | **Tipo**: `Bug` | **Asignado**: Daniel Alvarez | **Reportado por**: Nicole Fedele.
- **Problema**: Al ingresar `2409 Whitehaven Rd, Grand Island, NY, USA` (`14072`, `US`) en Checkout, la dirección aparece en el dropdown de Google Places, pero al seleccionarla y validarla falla.
- **Causa raíz**:
  1. En [useGooglePlacesAutocomplete.js](file:///home/coraje/legion_code/mercury/frontend/hooks/useGooglePlacesAutocomplete.js#L440-L494), `parseAddressComponents` solo extrae `city` desde `locality`, `sublocality_level_1` (agregado en `WEBDEV-745` para NYC boroughs) y `postal_town` (UK).
  2. En EE. UU., *towns* como **Grand Island, NY** suelen devolverse en Google Places como `administrative_area_level_3` (sin `locality`), dejando `city` vacío (`""`).
  3. Al pulsar **Validate** en [AddressForm.js](file:///home/coraje/legion_code/mercury/frontend/components/checkout/AddressForm.js#L260-L297), el endpoint [route.js](file:///home/coraje/legion_code/mercury/frontend/app/api/validate-address/route.js#L46-L54) (`POST /api/validate-address`) rechaza la petición con HTTP `400` (`"We cannot validate that address, please re-enter it and select one from the list."`) antes de llamar a FedEx.
- **Solución recomendada**: Ampliar `parseAddressComponents` en [useGooglePlacesAutocomplete.js](file:///home/coraje/legion_code/mercury/frontend/hooks/useGooglePlacesAutocomplete.js#L440-L494) con resolución por prioridad explícita (`locality` → `sublocality_level_1` → `sublocality` → `postal_town` → `administrative_area_level_3` → `neighborhood`), excluyendo `administrative_area_level_2` (condado). Opcionalmente, complementar en `/api/validate-address` para que FedEx pueda resolver `city` si llegara vacío.
- **Impacto y Dificultad**: **Baja** — solo afecta al repositorio `frontend` (sin cambios de schema GraphQL, Gateway, microservicios ni Magento).
