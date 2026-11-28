# Análisis WEBDEV-949

*Generado: 2026-11-26 00:04*

Se completó el análisis de **WEBDEV-949** (*Disabled Product Still Showing on PDP Due to Product MS Cache*, estado `Review /Validation`, prioridad `Highest`, asignado a Daniel Alvarez).

### Resumen Ejecutivo

- **Contexto previo**: En julio de 2026, Guillermo Siperman mergeó dos PRs (`cache` PR #20 / `391b990` y `magento` PR #330 / `67d08cd1`) añadiendo [ProductCacheInvalidator.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Catalog/Observer/ProductCacheInvalidator.php) sobre `catalog_product_save_after`. Sin embargo, QA (Shannon McLean y Gerardo Chavez) siguió reproduciendo fallos en julio y agosto.
- **Por qué siguió fallando**:
  1. **Timing pre-commit**: [adminhtml/events.xml](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Catalog/etc/adminhtml/events.xml#L12-L14) dispara `ProductCacheInvalidator` en `catalog_product_save_after` (antes del `COMMIT` SQL), permitiendo que lecturas concurrentes re-cacheen el estado `Enabled` previo.
  2. **Mecanismo legacy vs `DownstreamProductInvalidator`**: `ProductCacheInvalidator` llama directamente `DELETE mercury-cache:3000/clear-prefix/10` omitiendo `product-data-<sku>` y `print-product-<sku>` y sin invalidar el `url` MS. Ya existe [DownstreamProductInvalidator.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Catalog/Model/Cache/DownstreamProductInvalidator.php) (`WEBDEV-1346`), que invoca `POST /cache/invalidate` en `products` MS ([cache.controller.ts](file:///home/coraje/legion_code/mercury/products/src/cache/cache.controller.ts#L43-L68)) para limpiar las 5 claves por SKU en los 5 store views.
  3. **Rutas no cubiertas**: Al estar solo en `adminhtml/events.xml` sobre `catalog_product_save_after`, no cubre deshabilitación por **Mass Action** (`Update Attributes`) ni flujos fuera de Admin UI.
  4. **Crash en Frontend**: En [options.js](file:///home/coraje/legion_code/mercury/frontend/components/product/options.js#L209), `.includes('-')` sobre `defaultProduct.variant` / `opt.variant` (líneas 209, 304 y 332) lanza `TypeError: Cannot read properties of null (reading 'includes')` cuando una variante deshabilitada llega con `variant: null` (reportado por Gerardo Chavez con `HGLS01-12N`).
- **Solución recomendada (Dificultad: Media)**: Migrar `ProductCacheInvalidator` a [events.xml](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Catalog/etc/events.xml) en `catalog_product_save_commit_after` usando `DownstreamProductInvalidator`, cubrir `catalog_product_attribute_update_after` (Mass Action) y agregar null-check a `variant` en [options.js](file:///home/coraje/legion_code/mercury/frontend/components/product/options.js).

📄 **Reporte completo**: [WEBDEV-949.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-949.md)
