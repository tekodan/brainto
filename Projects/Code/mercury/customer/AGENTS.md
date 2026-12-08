# Customer Microservice

- **Port:** HTTP 3000, TCP 3002
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB + MongoDB (mongoose)
- **Redis:** DB 9, 30 min TTL

## Notable
- Hybrid architecture: direct DB (30-50ms) with GraphQL fallback
- 670x faster than pure GraphQL approach
- Brute-force protection: 3-strike policy, dual-layer (MongoDB + Magento)
- Multi-session support
- European address resolution with region fallback chain
- Command Pattern
