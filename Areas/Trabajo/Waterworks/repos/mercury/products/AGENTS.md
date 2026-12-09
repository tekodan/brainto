# Products Microservice

- **Port:** 3001
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB (via connector)
- **Redis:** DB 10, 1 hour TTL
- **Key dependencies:** `@waterworks/magento-mercury-nest-magento-connector`

## Notable
- Price federation via TCP to prices service
- Category products with filters
- Family/collection support
- Event-based cache invalidation: category keys prefixed `cat:{id}:*`
