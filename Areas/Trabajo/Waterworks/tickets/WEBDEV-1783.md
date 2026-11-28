# Análisis WEBDEV-1783

*Generado: 2026-11-25 23:43*

Se completó el análisis del ticket **WEBDEV-1783** (*NEW USER PW set up*, estado actual: `Review /Validation`, prioridad `Medium`, asignado a Daniel Alvarez). El reporte completo quedó guardado en [WEBDEV-1783.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1783.md).

### Resumen Ejecutivo

- **Síntoma**: El correo de configuración de contraseña para un nuevo usuario incluye un enlace al backend de Magento (`https://be.waterworks.com/index.php/customer/account/createPassword/?id=157336&token=...`), el cual carga una **página en blanco** sin formulario.
- **Causa raíz (2 factores combinados)**:
  1. **Template de correo sin migrar a Mercury**: Aunque [Notification.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Mail/Plugin/Customer/Email/Notification.php#L152-L198) ya inyecta `mercury_reset_url` en `newAccount()`, el tema `Waterworks/legacy` no tiene override para `account_new_no_password.html` (usado por `NEW_ACCOUNT_EMAIL_REGISTERED_NO_PASSWORD` / `customer/create_account/email_no_password_template`), por lo que cae al archivo base [account_new_no_password.html](file:///home/coraje/legion_code/mercury/magento/vendor/magento/module-customer/view/frontend/email/account_new_no_password.html) con `$this.getUrl($store,'customer/account/createPassword/',...)`. Además, el data patch de `MER-1175` ([UpdatePasswordResetUrlsForMercury.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Mail/Setup/Patch/Data/UpdatePasswordResetUrlsForMercury.php)) solo actualizó 3 cadenas literales en la tabla `email_template`.
  2. **Frontend Magento deshabilitado en `be.waterworks.com`**: [DisableFrontend.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Mercury/Observer/DisableFrontend.php#L22-L27) intercepta `controller_action_predispatch` y aplica `FLAG_NO_DISPATCH` a cualquier URI distinta de `/healthcheck`, devolviendo una respuesta vacía (página en blanco).
- **Solución recomendada**:
  1. Agregar el override `app/design/frontend/Waterworks/legacy/Magento_Customer/email/account_new_no_password.html` usando `$mercury_reset_url` (alineado con [AdminAccountCreation.html](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Mail/Setup/source/AdminAccountCreation.html)).
  2. Crear un Data Patch en `Waterworks\Mail\Setup\Patch\Data\` que asegure que `customer/create_account/email_no_password_template` y cualquier fila restante en `email_template` apunten a `$mercury_reset_url`.
  3. (Defensa en profundidad) En `DisableFrontend`, redirigir `/customer/account/createPassword` hacia la ruta ya existente de Mercury [page.js](file:///home/coraje/legion_code/mercury/frontend/app/%5Bstore%5D/account-dashboard/resetpassword/page.js) (`/{store}/account-dashboard/resetpassword?email=...&token=...`) para rescatar enlaces antiguos.
- **Repositorio impactado**: `magento` (no requiere cambios en `frontend` ni en el schema GraphQL).
- **Dificultad estimada**: **Media**.
- **Nota sobre fuentes**: No se encontraron ramas/commits para `WEBDEV-1783` en los repositorios locales ni hilos técnicos adicionales en Slack; Bitbucket MCP devolvió HTTP 401 (`AUTHENTICATION_REQUIRED`), por lo que no se pudieron consultar PRs remotos vía API.
