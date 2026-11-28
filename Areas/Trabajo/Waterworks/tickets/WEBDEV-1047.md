# Análisis WEBDEV-1047

*Generado: 2026-11-25 23:26*

El análisis completo del ticket **WEBDEV-1047** (*Client ubable to reset password- account Not locked*) quedó guardado en [WEBDEV-1047.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1047.md).

### Resumen ejecutivo

1. **Qué está pasando (3 causas identificadas en producción y código)**:
   - **Token de reset invalidado / expirado + mensaje genérico en Frontend (causa principal)**: Cada solicitud de *Forgot Password* regenera `rp_token` en Magento y cancela enlaces anteriores. Cuando el usuario usa un correo previo, Magento devuelve `"The password token is mismatched..."`.
     - **Backend (`magento-auth` v2.4.5, PR #19 — ya mergeado en `main`)**: [identity.service.ts](file:///home/coraje/legion_code/mercury/magento-auth/src/services/identity.service.ts#L828-L892) ya pre-desbloquea la cuenta y mapea los errores de Magento a 3 mensajes accionables mediante `mapResetPasswordError()`.
     - **Frontend (`WEBDEV-1485`, subtarea *In Progress* — pendiente)**: [page.js](file:///home/coraje/legion_code/mercury/frontend/app/%5Bstore%5D/account-dashboard/resetpassword/page.js#L107-L115) en `main` sigue mostrando el mensaje genérico `"Unable to reset password at the moment. Please try again later."` sin leer `err?.response?.errors?.[0]?.message`. Existe un WIP de referencia en `stash@{6}` (`On fix/WEBDEV-1047: WIP-WEBDEV-1047 before WEBDEV-1340`) en `frontend` con el mapeo y las traducciones en `locales/{us_en,uk_en,fr_en,fr_fr}.json`.
   - **Login de aplicantes Trade con compañía pendiente (`"Failed to generate authentication token"`)**: Según el diagnóstico de Matias Denda (2026-08-14), en [identity.service.ts](file:///home/coraje/legion_code/mercury/magento-auth/src/services/identity.service.ts#L132-L167) la validación de contraseña pasa, pero `magentoConnector.getMagentoCustomerToken()` falla porque la compañía sigue *pending approval* en Magento, devolviendo `Failed to generate authentication token`. Esta parte aún no tiene fix implementado ni sub-ticket separado.
   - **Emails sin cuenta en Forgot Password**: Comportamiento esperado por seguridad (anti-enumeración) en [forgotpassword/page.js](file:///home/coraje/legion_code/mercury/frontend/app/%5Bstore%5D/account-dashboard/forgotpassword/page.js#L50-L59).

2. **Tickets relacionados**:
   - **Subtask**: `WEBDEV-1485` (*Show new error messages*, *In Progress*).
   - **Relacionados / duplicados**: `WEBDEV-1069` (*Done*, Spike), `WEBDEV-936` (*Deploy Validation*), y `WEBDEV-1403` (*To Do*, reporte duplicado con los mismos clientes).

3. **Dificultad estimada**: **Media** (completar `WEBDEV-1485` en `frontend` es de dificultad Baja al ya existir `magento-auth` v2.4.5 y el WIP en `stash@{6}`, pero el flujo completo incluye la segunda causa de compañías Trade pendientes en login).

4. **Siguiente paso recomendado**: Aplicar y llevar a PR el cambio de `WEBDEV-1485` en `frontend` (usando `stash@{6}` como base sobre `main`), y definir si la mejora del mensaje de aprobación pendiente Trade en `magento-auth` (`login()`) se incluye en `WEBDEV-1047` o se separa en un ticket propio.
