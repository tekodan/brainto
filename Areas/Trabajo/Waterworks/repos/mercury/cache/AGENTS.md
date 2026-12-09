# Cache Microservice

- **Port:** HTTP 3000, TCP 3006
- **Type:** REST-only (NOT a GraphQL subgraph) — TCP service
- **Backend:** Redis (local/dev) or DynamoDB (AWS/prod)

## Notable
- Two-tier caching: LRU memory cache (L1) + Redis/DynamoDB (L2)
- GZIP compression of cached values
- Cross-pod LRU invalidation via Redis Pub/Sub
- HTTP and TCP ports are different (3000 vs 3006)
