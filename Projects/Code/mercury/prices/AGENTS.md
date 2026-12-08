# Prices Microservice

- **Port:** 3003 (TCP + HTTP)
- **Type:** REST-only (NOT a GraphQL subgraph)
- **Database:** MariaDB (fallback) + M3 ERP
- **Redis:** DB 11, 1 week TTL

## Notable
- Dual pricing sources: M3 ERP (primary) + Magento GraphQL (fallback)
- `RUN_MODE=M3` (ERP) or `RUN_MODE=MAGENTO` (GraphQL fallback)
- Returns `-1` for all prices on error
- 1-week cache TTL in Redis
