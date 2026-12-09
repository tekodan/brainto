# Mercury — E-Commerce Platform

Multi-project workspace: Frontend → GraphQL Gateway → NestJS Subgraphs → Magento 2.4.7 (PHP 8.2) + MariaDB.

**All repos hosted on Bitbucket.**

## Quick Reference

| Area | File | Description |
|------|------|-------------|
| Architecture | [docs/_ecosystem/architecture.md](docs/_ecosystem/architecture.md) | System flow, gotchas, key decisions |
| Redis DBs | [docs/_ecosystem/redis-db-assignments.md](docs/_ecosystem/redis-db-assignments.md) | DB assignments per service |
| Docker | [docs/_ecosystem/docker-commands.md](docs/_ecosystem/docker-commands.md) | Make commands, prerequisites |
| Database | [docs/_ecosystem/database-access.md](docs/_ecosystem/database-access.md) | MariaDB access |
| Workflow | [docs/_ecosystem/workflow-conventions.md](docs/_ecosystem/workflow-conventions.md) | Branch naming, commits, closeout |
| Troubleshooting | [docs/_ecosystem/troubleshooting.md](docs/_ecosystem/troubleshooting.md) | Common issues and fixes |
| URLs | [docs/_ecosystem/key-urls.md](docs/_ecosystem/key-urls.md) | Local dev URLs |
| New Service | [docs/_ecosystem/adding-microservice.md](docs/_ecosystem/adding-microservice.md) | Steps to add a new microservice |

## Subprojects

| Subproject | Guide | Type |
|------------|-------|------|
| Frontend | [docs/frontend/AGENTS.md](docs/frontend/AGENTS.md) | Next.js 14 App Router |
| Gateway | [docs/gateway/AGENTS.md](docs/gateway/AGENTS.md) | Cosmo Router / Apollo Gateway |

### Microservices

Common patterns: [docs/microservices/_shared.md](docs/microservices/_shared.md)

| Service | Guide | Port | Type | Redis DB |
|---------|-------|------|------|----------|
| Auth | [docs/microservices/auth/AGENTS.md](docs/microservices/auth/AGENTS.md) | 3000 | Subgraph | — |
| Products | [docs/microservices/products/AGENTS.md](docs/microservices/products/AGENTS.md) | 3001 | Subgraph | 10 |
| Prices | [docs/microservices/prices/AGENTS.md](docs/microservices/prices/AGENTS.md) | 3003 | REST-only | 11 |
| Cart | [docs/microservices/cart/AGENTS.md](docs/microservices/cart/AGENTS.md) | 3000 | Subgraph | 10 |
| Checkout | [docs/microservices/checkout/AGENTS.md](docs/microservices/checkout/AGENTS.md) | 3000 | Subgraph | 12 |
| Customer | [docs/microservices/customer/AGENTS.md](docs/microservices/customer/AGENTS.md) | 3000 | Subgraph | 9 |
| Orders | [docs/microservices/orders/AGENTS.md](docs/microservices/orders/AGENTS.md) | 3000 | Subgraph | 10 |
| CMS Content | [docs/microservices/cms-content/AGENTS.md](docs/microservices/cms-content/AGENTS.md) | 3005 | Subgraph | 14 |
| SEO | [docs/microservices/seo/AGENTS.md](docs/microservices/seo/AGENTS.md) | — | Subgraph | 13 |
| Cache | [docs/microservices/cache/AGENTS.md](docs/microservices/cache/AGENTS.md) | 3006 | REST-only | — |
| Contact | [docs/microservices/contact/AGENTS.md](docs/microservices/contact/AGENTS.md) | 3000 | Subgraph | — |
| Locations | [docs/microservices/locations/AGENTS.md](docs/microservices/locations/AGENTS.md) | 3030 | Subgraph | 7 |
| M3 | [docs/microservices/m3/AGENTS.md](docs/microservices/m3/AGENTS.md) | Env | Subgraph | — |
| Project Folder | [docs/microservices/project-folder/AGENTS.md](docs/microservices/project-folder/AGENTS.md) | 3000 | Subgraph | 8 |
| URL Rewrites | [docs/microservices/url-rewrites/AGENTS.md](docs/microservices/url-rewrites/AGENTS.md) | 3004 | REST-only | 13 |

### Shared Libraries & Infra

| Project | Guide | Description |
|---------|-------|-------------|
| Connector | [docs/connector/AGENTS.md](docs/connector/AGENTS.md) | npm shared library, 162 handlers |
| Docker | [docs/docker/AGENTS.md](docs/docker/AGENTS.md) | Docker Compose orchestration |
| Pipelines | [docs/pipelines/AGENTS.md](docs/pipelines/AGENTS.md) | CI/CD Bitbucket Pipelines |

## Dependency Management (shared libraries)

- **Always install `@waterworks/*` libraries from the npm registry**, exactly as declared in each service's `package.json` / `pnpm-lock.yaml`.
- **Never** pack/link from a local library repo, `local-packages/*.tgz`, or hand-edit `node_modules` — it breaks on the next install and diverges from CI.
- Keep a valid npm token in `~/.npmrc` (CI injects `NPM_AUTH_TOKEN` at build time). Verify with `npm whoami` → 401/404 on install means the token expired, not that the package is missing (`@waterworks/*` are private packages).
- If a microservice needs a library version that isn't published yet: bump + publish the library properly, then update the service's `package.json`. Never work around it locally.
- To repair a broken `node_modules`: `rm -rf node_modules && pnpm install`. No manual fixes.
