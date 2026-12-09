# Project Folder Microservice

- **Port:** 3000
- **Type:** Apollo Federation subgraph (Gateway + Federation Host)
- **Database:** MariaDB (`project_folder*` tables)
- **Redis:** DB 8

## Notable
- Wishlist-like functionality with rooms
- Project folders can contain products grouped by room
- Auth validation via TCP to auth service
- Command Pattern
