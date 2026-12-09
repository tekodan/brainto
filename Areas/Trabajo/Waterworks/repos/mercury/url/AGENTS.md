# URL Rewrites Microservice

- **Port:** 3004
- **Type:** REST-only (NOT a GraphQL subgraph, no Apollo Federation)
- **Database:** MariaDB (`url_rewrite` table)
- **Redis:** DB 13, 24 hour TTL

## Notable
- REST-only service — listen on port 3004 (not 3000)
- Called by frontend middleware for every page navigation
- 95%+ cache hit rate
- Resolution strategies: URL rewrite table → Family/Collection → Product SKU → Simple Product
- No `@apollo/subgraph` dependency
