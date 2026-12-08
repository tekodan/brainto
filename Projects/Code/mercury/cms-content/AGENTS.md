# CMS Content Microservice

- **Port:** 3005
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB (via connector)
- **Redis:** DB 14, 30 min TTL

## Notable
- CMS pages and blocks
- Command Pattern with auto-discovery
- Early stage: only `getCmsHello` query implemented so far
