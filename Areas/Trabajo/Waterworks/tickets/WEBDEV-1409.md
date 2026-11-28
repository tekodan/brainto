# Análisis WEBDEV-1409

*Generado: 2026-11-25 23:28*

Se completó el análisis de **WEBDEV-1409** (*Search Results Page (SRP), at least one product is displaying “False” as the FROM PRICE*) y se guardó el reporte completo en [WEBDEV-1409.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1409.md).

### Resumen Ejecutivo

- **Estado actual**: El ticket está en **`Deploy Validation`** (categoría *Done*), asignado a Daniel Alvarez.
- **Causa raíz**:
  1. **Indexación Algolia (Magento)**: En `Algolia\AlgoliaSearch\Helper\Entity\Product\PriceManager\ProductWithChildren::getMinMaxPrices()`, `getSpecialPrice()` devuelve `false` cuando un producto hijo no tiene *special price* válido. El operador `??` del vendor no captura `false`, por lo que `min()` terminaba evaluando `false` y el indexador escribía `price.{CUR}.default = false` en Algolia. Además, hijos con precios inválidos (`<= 1` o `>= 99999`, como *service parts*) no se excluían como sí lo hace la Category PLP en `nest-magento-connector`.
  2. **Renderizado en Frontend**: [hit.js](file:///home/coraje/legion_code/mercury/frontend/components/search/hit.js#L194-L198) pasa `hit.price[currency]?.default` directo a [`LocalePrice()`](file:///home/coraje/legion_code/mercury/frontend/components/utils/locale.js#L7-L10), que solo filtra `null`/`undefined`; al recibir `false`, `false.toLocaleString(...)` producía `"false"`.
- **Fix ya implementado (PR #384 — MERGED)**:
  - En `magento` (`fix/WEBDEV-1409` → `main`, commit `823b8603`), se actualizó [Configurable.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Algolia/Helper/Entity/Product/PriceManager/Configurable.php) para excluir hijos con `finalPrice <= 1 || >= 99999`, hacer fallback con `is_numeric()` y aplicar `sanitizePriceFields()` antes de indexar en Algolia, junto con pruebas unitarias en [ConfigurableTest.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Algolia/Test/Unit/Helper/Entity/Product/PriceManager/ConfigurableTest.php).
- **Puntos clave para validación / cierre**:
  - Asegurar que en producción se haya ejecutado la reindexación de `algolia_products` tras el deploy de `magento` para limpiar registros previos con `default: false` (e.g. `BLS47A` en `/us_en/search?query=one%20hole%20lavatory`).
  - Opcionalmente, como defensa en profundidad, validar `typeof price === 'number'` en [locale.js](file:///home/coraje/legion_code/mercury/frontend/components/utils/locale.js#L7-L10) / [hit.js](file:///home/coraje/legion_code/mercury/frontend/components/search/hit.js#L194-L198) para que ningún booleano pueda mostrarse en UI.
