# Contact Microservice

- **Port:** 3000
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB
- **Redis:** (unspecified DB)

## Notable
- Public endpoints (no auth required — unusual for Mercury)
- Submits via Magento REST API (`POST /V1/contact/submit`, etc.)
- Form types: contact, lead generation, request information
- Command Pattern
