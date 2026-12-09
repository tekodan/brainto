# Locations Microservice

- **Port:** 3030
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB (`waterworks_locations*` tables)
- **Redis:** DB 7, 1 week TTL

## Notable
- Public endpoints (no auth required)
- Cache invalidation via Magento plugins: `InvalidateMercuryCachePlugin`, `InvalidateMercuryEmployeeCachePlugin`
- Showroom locations, employees, gallery images
- Command Pattern
