# Cart Microservice

- **Port:** 3000
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB
- **Redis:** DB 10

## Notable
- Command Pattern architecture with auto-discovery
- Smart Cart Resolution: for authenticated users, ignores frontend `cartId`, always resolves from JWT
- Supports coupons, sales consultant, project name attributes
- Auth validation via TCP to auth service
