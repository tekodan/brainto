# Magento Connector

- **Type:** npm shared library (`@waterworks/magento-mercury-nest-magento-connector ^3.5.x`)
- **Peer dep:** `@nestjs/common ^11.0.0`
- **Published to:** npm registry (NOT local file: link)

## Notable
- **162 total handlers**: 76 GraphQL + 78 database + 8 REST
- Triple strategy pattern: DatabaseService, GraphQLService, RestService
- Auto-discovery: add a file in the right directory = feature available
- Database queries are 160-670x faster than pure GraphQL
- **Default to the published npm version.** Only use `pnpm link` (never `npm link`) while actively developing the connector itself, and always restore the registry version from `package.json` before closing the ticket.
- If a microservice needs an unpublished change: bump the connector version, publish to npm, then update the microservice's `package.json`. Never ship a local tarball (`local-packages/*.tgz`) or a `file:` dependency — it diverges from CI and breaks the next install.
