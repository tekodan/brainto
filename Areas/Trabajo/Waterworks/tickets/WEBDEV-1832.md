# Análisis WEBDEV-1832

*Generado: 2026-11-25 23:53*

Análisis completado para **WEBDEV-1832** (*Magento Shops – Desktop and Mobile Image Upload Not Responding*) y guardado en [WEBDEV-1832.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1832.md).

### Resumen Ejecutivo

- **Estado en Jira**: `To Do` | **Prioridad**: `High` | **Tipo**: `Bug` | **Asignado**: Daniel Alvarez | **Reportado por**: Elissa Whitmore (`2026-11-24`).
- **Contexto**: En **Magento → Content → Shops** (ej. `page_id/1784`), los controles **Desktop Image** y **Mobile Image** de la sección *Header* no cargan las imágenes al hacer clic en *"Browse to find or drag image here"* o arrastrarlas (en `#marketing` de Slack, Elissa menciona *"it just goes back to this"*).
- **Antecedentes relacionados**:
  - `MER-1212` (commit `de75a5d9`) introdujo [media-uploader-mixin.js](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/ContentTool/view/adminhtml/web/js/shops/media-uploader-mixin.js) en `Waterworks_ContentTool` para que ambos uploaders (`#fileUploader` duplicado en el DOM) funcionaran en la misma página.
  - `WEBDEV-1195` (commits `36473fb0`, `3188aaa3`, ya en `main` / `v2.0.88`) actualizó la plataforma a **Adobe Commerce 2.4.9**.

### Hallazgos Técnicos Principales

1. **Mixin desfasado frente a Magento 2.4.9**: En [media-uploader-mixin.js](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/ContentTool/view/adminhtml/web/js/shops/media-uploader-mixin.js#L78), la validación de extensión es *case-sensitive* (`currentFile.extension`), mientras que el core 2.4.9 en [media-uploader.js](file:///home/coraje/legion_code/mercury/magento/vendor/magento/module-backend/view/adminhtml/web/js/media-uploader.js#L77) usa `currentFile.extension?.toLowerCase()`. Archivos con extensión en mayúsculas (`.PNG`, `.JPG`) son rechazados.
2. **Errores silenciosos en UI**: `media-uploader-mixin.js` instancia `new FileUploader(...)` sin contenedor DOM; cualquier rechazo en `onBeforeFileAdded`, error en `response.body.error` o fallo HTTP en `upload-error` se descarta sin mostrar alerta visible y deja el campo en el placeholder vacío.
3. **ACL heredado en el endpoint de upload**: [Action.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/ContentTool/Controller/Adminhtml/Shops/Upload/Action.php#L9) extiende `Magento\Catalog\Controller\Adminhtml\Category\Image\Upload` sin sobrescribir `_isAllowed()`, por lo que exige `Magento_Catalog::categories` (si el rol no lo tiene, devuelve 403 y Uppy falla silenciosamente).

### Siguiente Paso Recomendado

- **Dificultad estimada**: **Media** (contenido en `magento` / `Waterworks_ContentTool`, sin cambios de DB ni Gateway).
- Reproducir `content/shops/edit/page_id/1784/` con DevTools (Console + Network) para confirmar si el bloqueo ocurre al abrir el selector o tras elegir el archivo, y aplicar el fix en `media-uploader-mixin.js` (normalización `.toLowerCase()` + alertas visibles con `Magento_Ui/js/modal/alert`) y `_isAllowed()` en `Upload/Action.php`.
