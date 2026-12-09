# Checkout Microservice

- **Port:** 3000
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB
- **Redis:** DB 12, 1 hour TTL

## Notable
- Federation REFERENCE pattern (does not own Cart entity)
- Braintree credit card payments (PCI DSS SAQ A compliant)
- Tax exemption via Avalara (v1.6.0+)
- Multi-step checkout flow
- Ownership validation via auth service
