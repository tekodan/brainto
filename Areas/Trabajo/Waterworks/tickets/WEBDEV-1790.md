# Análisis WEBDEV-1790

*Generado: 2026-11-25 23:46*

Se completó el análisis de **WEBDEV-1790** (*Bug: UK PDP Displays Disabled Simple Product Variants / SKU Does Not Update*) y se guardó el reporte completo en [WEBDEV-1790.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1790.md).

### Resumen Ejecutivo

- **Síntoma**: En la PDP de UK (`uk_en`) para `DSLS10`, el dropdown muestra **2** variantes aunque solo **1** simple SKU está habilitado para UK, y al cambiar de opción el SKU mostrado no se actualiza.
- **Causa raíz**:
  1. **Desincronización en Magento GraphQL**: `variants` ([Collection.php](file:///home/coraje/legion_code/mercury/magento/vendor/magento/module-configurable-product-graph-ql/Model/Variant/Collection.php#L178-L181)) sí filtra hijos por `Status::STATUS_ENABLED` del store view actual (`uk_en`), devolviendo 1 variante. En cambio, `configurable_options` ([OptionSelectBuilder.php](file:///home/coraje/legion_code/mercury/magento/vendor/magento/module-configurable-product/Model/ResourceModel/Attribute/OptionSelectBuilder.php#L45-L107) y el plugin custom [OptionsCollectionPlugin.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/ConfigurableProduct/Plugin/ConfigurableProductGraphQl/OptionsCollectionPlugin.php#L129-L164) introducido en `WEBDEV-1162`) no filtra por `status` a nivel de store view, devolviendo ambos valores.
  2. **Microservicio `products`**: [products.service.ts](file:///home/coraje/legion_code/mercury/products/src/products/products.service.ts#L760-L878) construye `options` desde `productData.variants` (1 variante) pero reenvía `configurable_options` sin cruzarlo con las variantes válidas.
  3. **Frontend**: [options.js](file:///home/coraje/legion_code/mercury/frontend/components/product/options.js#L51-L118) renderiza el dropdown desde `product.configurable_options` (2 opciones) y al seleccionar la opción deshabilitada en UK no encuentra match en `options` (`variants`), por lo que nunca ejecuta `setSimpleProduct(...)` y el SKU no cambia.
- **Solución recomendada**:
  - **En `magento` (`Waterworks_ConfigurableProduct`)**: Filtrar por `status = Enabled` por `store_id` (`COALESCE(store, default)`) y `website_id` tanto en `OptionsCollectionPlugin` como en `OptionSelectBuilderInterface` (área `graphql`), manteniendo el soporte de `WEBDEV-1162` para productos deshabilitados en `store_id = 0` pero habilitados en un store específico.
  - **En `products` (defensivo)**: En [products.service.ts](file:///home/coraje/legion_code/mercury/products/src/products/products.service.ts#L837-L846), filtrar `configurable_options[].values` contra los `value_index` presentes en `variants` para no exponer opciones sin variante asociada.
- **Dificultad estimada**: **Media** (no requiere cambios de schema federado; implica ajustar SQL/plugins EAV multi-store en Magento, filtro defensivo en `products` e invalidar caché Redis del producto).
