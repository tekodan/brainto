# Análisis WEBDEV-1760

*Generado: 2026-11-25 23:36*

Se completó el análisis integral del ticket **WEBDEV-1760** (*Search- Smyth Berkley Mega Styles*, actualmente en **Testing & QA**) y se guardó el reporte completo en [WEBDEV-1760.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1760.md).

### Resumen ejecutivo

- **Problema**: Al buscar `Smyth`, `Berkley`, `Bathtub(s)` o variantes con espacios/typos (ej. `"smyth "`, `"smyth berkley"`), el storefront mostraba estilos individuales en lugar de únicamente los Mega Styles, y las búsquedas de `"smyth"` / `"berkley"` no siempre redirigían de forma consistente a su Family page.
- **Causa raíz**:
  1. **Frontend (Algolia)**: [search.js](file:///home/coraje/legion_code/mercury/frontend/components/search/search.js) y [header.js](file:///home/coraje/legion_code/mercury/frontend/components/header/header.js) no filtraban por `visibility_search = 1` (atributo que Magento sí indexa en [RecordBuilder.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Algolia/Service/Product/RecordBuilder.php)), permitiendo que estilos configurados solo para catálogo (`visibility_search = 0`) aparecieran en SRP y autocomplete.
  2. **Normalización de query**: [proxy.js](file:///home/coraje/legion_code/mercury/frontend/proxy.js) y [autocomplete.js](file:///home/coraje/legion_code/mercury/frontend/components/header/autocomplete.js) no hacían `.trim()` ni colapsaban espacios múltiples, rompiendo el match de URL rewrites para queries como `"smyth "`.
  3. **Familias por tienda**: En Magento, las familias `smyth` y `berkley` requieren `enabled_stores = 6` (US + UK) para que `url-rewrites` no las marque como `disabled_in_store`.
- **Estado actual en código**: Ya existen ramas `fix/WEBDEV-1760` con commits de Daniel Alvarez en:
  - `frontend` (`2e57bd34`, v`1.6.653`): normalización en `proxy.js` / `autocomplete.js` y filtro `visibility_search = 1` en `search.js` / `header.js`.
  - `magento` (`b8aad4d1`): Data Patch [EnableSmythAndBerkleyFamilies.php](file:///home/coraje/legion_code/mercury/magento/app/code/Waterworks/Family/Setup/Patch/Data/EnableSmythAndBerkleyFamilies.php).
- **Dificultad estimada**: **Media** (coordina `frontend` + Data Patch en `magento` + dependencia de visibilidad en Magento Admin / índice Algolia).
- **Nota sobre fuentes**: Bitbucket MCP devolvió `401 AUTH_INVALID` en esta sesión, por lo que los PRs en Bitbucket no pudieron consultarse vía API (se inspeccionaron las ramas `origin/fix/WEBDEV-1760` en local).

En [WEBDEV-1760.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1760.md) encontrarás el inventario completo (Jira, Slack, código, commits), riesgos de caché/Algolia y el plan de verificación para Dev y QA.
