# Análisis WEBDEV-827

*Generado: 2026-11-26 00:02*

Se ha completado el análisis del ticket **WEBDEV-827 (*Admin Table for Pages*)** y se ha generado el reporte completo en [WEBDEV-827.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-827.md).

### Resumen Ejecutivo

- **Estado actual**: `In Progress` (Prioridad: `High`, Tipo: `Spike`, Asignado a: Daniel Alvarez).
- **Contexto**: En octubre de 2026 se implementó y mergeó el módulo `Waterworks_CmsPagesMatrix` (PR #391 en `magento-mercury-magento`, menú **Content → Pages Matrix**). El **2026-11-23**, Nicole Fedele devolvió el ticket desde **UAT** con dos observaciones:
  1. *"i don’t see the storviews assigned in my view."*
  2. *"Also, how do we know if the page is the same across all stores - aka Global or if it is Unique per store due to different links or other changes between?"*

### Hallazgos clave en el código

1. **Visibilidad de Store Views**: En [DataProvider.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/CmsPagesMatrix/Ui/Component/DataProvider.php) y [waterworks_cmspagesmatrix_listing.xml](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/CmsPagesMatrix/view/adminhtml/ui_component/waterworks_cmspagesmatrix_listing.xml), la columna `store_names` (**Store Views**) sí está implementada y alimentada por `store_id`. Que no aparezca en su vista apunta a: bookmark/columnas ocultas (`ui_bookmark` / `columnsControls`), scroll horizontal (9 columnas), estar mirando el grid nativo **Content → Pages**, o un caso sin relación en `cms_page_store` (devuelve `""`). *(La captura adjunta en Jira no fue inspeccionada visualmente).*
2. **Global vs. Única por contenido/links**: Actualmente `DataProvider.php` solo evalúa `store_id` (`Scope`: `all`, `stores`, `mixed`) y `COUNT(DISTINCT page_id) > 1` por `identifier` (`URL Key Copies`: `Duplicated` / `Unique`). **No compara** `content`, `content_heading`, `title` ni links entre copias con el mismo URL Key, y además `Scope` y `URL Key Copies` no son filtrables ni ordenables.

### Solución recomendada y Dificultad

- **Opción recomendada**: Extender la colección del grid (`Magento\Cms\Model\ResourceModel\Page\Grid\Collection`) para calcular por SQL un hash de contenido por `identifier` (distinguiendo `Global (Single)`, `Unique (Single)`, `Identical Copies` y `Unique per Store (Different Content)`), habilitar filtros/ordenamiento en `Scope`, `URL Key Copies` y la nueva columna, y asegurar la visibilidad por defecto de los store views.
- **Repositorio impactado**: únicamente `magento` (`Waterworks_CmsPagesMatrix`).
- **Dificultad**: **Media** (aislado en un módulo de Magento Admin, sin impacto en `frontend`, `gateway` ni microservicios).

📄 **Reporte completo y plan de testeo Dev/QA**: [WEBDEV-827.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-827.md)
