# Análisis WEBDEV-289

*Generado: 2026-11-25 23:58*

Se ha completado el análisis del ticket **WEBDEV-289** (*SIMPLE SKU PLP DISPLAY*) y se guardó el reporte completo en [WEBDEV-289.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-289.md).

### Resumen ejecutivo de hallazgos

- **Estado actual**: `In Progress` (asignado a Daniel Alvarez, reportado por Shannon McLean). Ya tuvo un fix parcial en `nest-magento-connector` (PR #285, commit `4db8503` el 2026-08-11), tras el cual QA reportó el 2026-08-27 que al seleccionar **Black** aparecen **múltiples opciones para `BLACK`**, ambas marcadas como seleccionadas.
- **Causas raíz identificadas** en [get-category-products.handler.ts](file:///home/coraje/legion_code/mercury/nest-magento-connector/lib/handlers/products/get-category-products.handler.ts):
  1. **Opciones duplicadas (`BLACK` x2)**: `query_filters` une con `UNION ALL` la 2.ª rama (`catalog_product_entity_int` directo sobre `p`, usando `PRODUCT_FILTER_MULTIPLE`) y la 3.ª rama (`catalog_product_entity_int` sobre `child` vía `catalog_product_relation`, usando `PRODUCT_FILTER`). Luego `filterRowsMap` hace `options.push(...)` sin deduplicar por `value_key` (`option_id`). Como [categoryFilters.js](file:///home/coraje/legion_code/mercury/frontend/components/category-page/categoryFilters.js#L281) evalúa `isChecked` por `(attribute_code, item.value)`, ambas entradas duplicadas se marcan como seleccionadas.
  2. **Productos `simple` excluidos de `price` y `trade_price`**: Las subconsultas de `price` y `trade_price` dentro de `query_filters` hacen `INNER JOIN catalog_product_relation` hacia `child`, por lo que los SKUs `simple` nunca aportan a los rangos de precio en facetas (a diferencia de `FILTERS_QUERY`, que sí tiene `UNION` para `simple`).
- **Solución recomendada**: En [get-category-products.handler.ts](file:///home/coraje/legion_code/mercury/nest-magento-connector/lib/handlers/products/get-category-products.handler.ts), consolidar/deduplicar opciones por `(attribute_code, value_key)` (idealmente desde SQL para mantener conteos exactos de productos distintos) e incluir `p.type_id = 'simple'` mediante `UNION` en las facetas `price` y `trade_price`.
- **Repositorios impactados y dificultad**: **Alta** — requiere cambios en `nest-magento-connector` (publicar nueva versión en npm), actualizar la dependencia en `products` (`package.json` / `pnpm-lock.yaml`) y limpiar la caché de Redis DB 10 (`cat:*`). No requiere cambios de schema GraphQL ni en `frontend`.
