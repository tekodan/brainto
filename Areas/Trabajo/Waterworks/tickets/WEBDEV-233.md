# Análisis WEBDEV-233

*Generado: 2026-11-25 23:55*

Se completó el análisis integral de **WEBDEV-233** (`SEARCH: Mega STyle Production`, actualmente en **Testing & QA**, asignado a Daniel Alvarez) y se generó el reporte en [WEBDEV-233.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-233.md).

### Resumen ejecutivo

- **Problema**: Aunque el 404 original al buscar `bkbt57` dejó de ocurrir, los **estilos individuales** de los Mega Styles (como Berkley y Smyth) siguen apareciendo en `/search` y en el autocomplete del header, cuando el negocio acordó mostrar **únicamente el Mega Style** (confirmado también en el ticket relacionado `WEBDEV-1760`, actualizado hoy junto a `WEBDEV-233`).
- **Causa raíz encontrada**:
  1. En `magento`, el PR #368 (`fix/WEBDEV-233`, commit `630325f6`) agregó el Data Patch [UpdateMegaProductVisibilityToCatalog.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Catalog/Setup/Patch/Data/UpdateMegaProductVisibilityToCatalog.php) para cambiar la visibilidad de los configurables individuales (que comparten hijos con `MEGA_PRODUCT_SKUS`) a `Visibility::VISIBILITY_IN_CATALOG` (`2`).
  2. Sin embargo, el indexador de Algolia en Magento ([ProductHelper.php](file:///home/coraje/legion_code/mercury/magento/vendor/algolia/algoliasearch-magento-2/Helper/Entity/ProductHelper.php#L178)) indexa todos los productos visibles en sitio (`getVisibleInSiteIds()`, que incluye `VISIBILITY_IN_CATALOG`), marcando esos registros con `visibility_search: 0` y `visibility_catalog: 1` ([RecordBuilder.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Algolia/Service/Product/RecordBuilder.php#L175-L181)).
  3. El módulo estándar de Algolia filtra en frontend con `visibility_search=1`, pero el frontend headless de Mercury **no aplica ese filtro** ni en [search.js](file:///home/coraje/legion_code/mercury/frontend/components/search/search.js#L949) (`<Configure hitsPerPage={24} />`) ni en [header.js](file:///home/coraje/legion_code/mercury/frontend/components/header/header.js#L238-L246) (`getAutocompleteSources`).
- **Solución recomendada (Dificultad: Media)**:
  1. **Frontend**: Agregar `numericFilters: ['visibility_search=1']` en `<Configure>` de [search.js](file:///home/coraje/legion_code/mercury/frontend/components/search/search.js#L949) y en `params` de `productIndexName` dentro de `getAutocompleteSources` en [header.js](file:///home/coraje/legion_code/mercury/frontend/components/header/header.js#L243).
  2. **Validación previa en Algolia / Magento**: Confirmar que `visibility_search` está configurado en `attributesForFaceting` en Algolia y que `UpdateMegaProductVisibilityToCatalog` se ejecutó correctamente en el ambiente.
  3. *(Alternativa/complemento en Magento)*: Excluir los estilos individuales directamente en `ProductHelper::afterGetProductCollectionQuery` mediante un plugin en `Waterworks\Algolia\Plugin\`, siguiendo el patrón de [ExcludeSampleProducts.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Algolia/Plugin/ExcludeSampleProducts.php).
