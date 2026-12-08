# Orders Microservice

- **Port:** 3000
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB
- **Redis:** DB 10, 30 min TTL

## Notable
- Dual order sources: Magento (modern) + JDE legacy (historical)
- JDE access via `jde_customer_code` EAV attribute
- LazyQL for lazy field resolution
- All queries require JWT auth (`@Protected()` decorator)
- TCP connection to customer service is critical (exits on failure)
- Command Pattern
