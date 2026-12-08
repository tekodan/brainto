# ZenComanda — Agent Instructions

POS system for a tapas bar. NestJS 11 backend + Next.js 16 (React 19) frontend + PostgreSQL 16. npm workspaces: `backend`, `frontend`, `shared`. **Node 20** (CI + Dockerfile pin; no `engines` field in any package.json).

> **Warning:** `README.md` is stale (says Next.js 14, Redis, and lowercase passwords). Trust this file and the executable config instead.

## Critical Commands

```bash
# Infrastructure (PostgreSQL only — no Redis)
npm run db:up
npm run db:down

# Development (from repo root)
npm run dev              # Both servers via concurrently
npm run dev:backend      # :3001
npm run dev:frontend     # :3000

# Database (after schema changes)
npm run db:migrate       # cd backend && npx prisma migrate dev
npm run db:seed          # cd backend && npm run seed
npm run db:studio        # Prisma Studio

# Hard reset (needed before E2E)
cd backend && npx prisma migrate reset --force && npm run seed

# Type-check / lint
npx tsc --noEmit         # run inside backend/frontend/shared
npm run lint             # backend or frontend

# Tests
npx jest src/orders/orders.controller.spec.ts          # single backend test
cd backend && npm test                                 # unit tests
cd frontend && npx vitest run src/app/caja/__tests__   # single frontend suite
cd frontend && npx vitest run                          # frontend tests
cd backend && npx prisma migrate reset --force && npm run seed && npm run test:e2e
```

**E2E tests modify the database. Always reset + seed before running.**

## Environment

Copy `backend/.env.example` to `backend/.env`. Required vars are enforced by `backend/src/config/config.validation.ts`.

```env
NODE_ENV=development
PORT=3001
DATABASE_URL="postgresql://zencomanda:zencomanda123@localhost:5432/zencomanda?schema=public"
JWT_SECRET="min-32-char-random-secret"
ACCESS_TTL=15m          # NOT JWT_EXPIRATION
REFRESH_TTL=7d
CORS_ORIGIN=http://localhost:3000
UPLOAD_MAX_SIZE_MB=5
BCRYPT_COST=12

# Required in production
COOKIE_SECRET="min-16-char-secret"

# Verifactu / company certificate encryption (32+ bytes)
COMPANY_CERT_ENCRYPTION_KEY="dev-only-32-byte-encryption-key-aa"
```

For production builds the frontend needs:

```env
NEXT_PUBLIC_API_URL=https://your-domain.com/api       # Axios / fetch base
NEXT_PUBLIC_WS_URL=https://your-domain.com/events    # Socket.IO namespace (see useSocket.tsx)
```

## Architecture Gotchas

### Next.js 16 is not standard Next.js

`"next": "16.2.6"` with React 19 has breaking API changes. Check `node_modules/next/dist/docs/` before writing frontend code. See `frontend/AGENTS.md` for the focused warning.

### Database must be running first

Backend fails on Prisma connect if PostgreSQL isn't up. Run `npm run db:up` first.

### Migration workflow

After changing `backend/prisma/schema.prisma`:

```bash
npm run db:migrate   # creates + applies migration
```

Do **not** just run `prisma generate` — that only regenerates the client.

CI uses `prisma migrate deploy` (not `dev`) and `migrate reset --force --skip-seed` — the `--skip-seed` is intentional; CI re-seeds with `npm run seed` before e2e.

### No Redis

`docker-compose.yml` only has PostgreSQL. WebSocket and the AEAT outbox run on PostgreSQL, not Redis.

### WebSocket is mounted manually, not via adapter

`backend/src/main.ts:94-153` attaches socket.io to the underlying http server **after** `app.listen()` and then re-points the `EventsGateway`'s `@WebSocketServer()` to the manual `/events` namespace. The standard `app.useWebSocketAdapter(new SocketIoAdapter(app))` pattern is **intentionally not used** — with `@nestjs/websockets@11.1.20` + `socket.io@4.8.3` the adapter is wired before CORS overrides and the `/events` namespace never attaches (caja stops receiving `bill_requested`). If you "fix" this by re-introducing the adapter, you will silently break caja realtime. Read the long comment in `main.ts` before touching WS bootstrap.

Frontend mirror: `frontend/src/hooks/useSocket.tsx` deliberately does **not** force `transports: ['websocket']` for the same reason — the polling handshake lets the server guide the upgrade.

### Monorepo / shared package

- `@zencomanda/shared` lives in `shared/`. It exports Zod schemas and enums used by both backend and frontend.
- Workspaces are defined in root `package.json`.
- The frontend consumes `@zencomanda/shared` via the workspace symlink; production builds need the monorepo root as base directory.

### Pre-commit / lint-staged / pre-push

- **pre-commit** → `npx lint-staged` which runs `tsc --noEmit` only (per workspace). ESLint and Prettier are **not** enforced.
- **pre-push** → `cd backend && npm test -- --bail --findRelatedTests` (backend unit tests for files staged in the commit, bail on first failure).

Run the full lint explicitly with `npm run lint` in `backend/` or `frontend/`.

## Business Logic Quirks

### Tapas are complimentary

Products with `type: TAPA` have `price: 0`. They are free with drinks (`isTapaEligible` on products drives tapa-round creation). `TapaRound` tracks the sequence per table.

### IVA (tax) inheritance

Resolution order: `product.taxGroup ?? product.category.taxGroup ?? defaultTaxGroup`. `OrderItem` also stores a snapshot of the applied rate in `taxRate`/`taxGroupId`.

### Product variants

Products can have `ProductVariant[]` (e.g. beer sizes). In orders, `variantId` determines `unitPrice`, not `product.price`.

### Soft-delete pattern

Key models have `deletedAt`. All `findAll` methods filter `deletedAt: null` automatically.

### Table zones

`Table.zone` is a free `String` (historically `SALON`, `TERRAZA`, `BARRA`). There is also a configurable `Zone` model with visual layout coordinates.

### PIN authorization

Users have an optional `pin`. It is required to cancel items when status is `PREPARING`.

### Multi-role + browser tabs

A user can have multiple roles. The JWT carries the full `roles` array. The active role per browser tab is derived from the URL prefix (`/mesero` → `WAITER`, `/caja` → `CASHIER`, etc.). `RolesGuard` accepts any user that has at least one of the endpoint's required roles. Frontend routing rules live in `frontend/src/lib/roles.ts` and the edge middleware is `frontend/src/proxy.ts` (Next.js 16 names the middleware file `proxy.ts`; do not grep for `middleware.ts`).

### Cash register shifts

Orders and invoices are auto-assigned to the currently open `Shift` for the user. Reports X/Y/Z depend on shift data.

### Verifactu / invoicing

Invoices use legal numbering via `InvoiceSerie` + `numberInSerie`. Closing an order creates an `Invoice`, queues an `AeatOutbox` row, and a cron/outbox worker handles AEAT submission. Company certificates are encrypted with `COMPANY_CERT_ENCRYPTION_KEY`.

## Code Structure

### Backend modules

NestJS modules under `backend/src/`: auth, users, tables, products, categories, orders, invoices, deliveries, tapas (`tapa.module.ts`), tax-groups, tickets, company, websocket, formulas, upload, reports, zones, shifts, certificates, verifactu, allergens, health, common, prisma.

### Frontend routes

Next.js App Router in `frontend/src/app/`: `login`, `seleccionar-rol`, `admin` (with reports subroutes), `mesero`, `cocina`, `caja`, `repartidor`.

### WebSocket

Socket.io namespace `/events` on `ws://localhost:3001/events`. Events actually emitted by `EventsGateway`: `new_order`, `item_ready`, `item_status_changed`, `item_delivered`, `bill_requested`, `payment_completed`, `table_freed`. The frontend constant `frontend/src/lib/events.ts` is the single source of truth for event names.

## Testing

### Verified counts (as of last run)

| Suite | Command | Count | Failures |
|---|---|---|---|
| Backend unit | `cd backend && npm test` | 20 suites / 164 tests | 0 |
| Frontend | `cd frontend && npx vitest run` | 9 files / 47 tests | 0 |
| E2E | reset + seed + `npm run test:e2e` | 8 suites | 1 (`cash-reports.e2e-spec.ts` expects 2 seeded shifts, gets 1) |

### Test credentials

| Role | Email | Password | Roles |
|---|---|---|---|
| Admin | `admin@zencomanda.com` | `Admin123` | `ADMIN` |
| Waiter | `carlos@zencomanda.com` | `Mesero123` | `WAITER` |
| Kitchen | `ana@zencomanda.com` | `Cocina123` | `KITCHEN` |
| Cashier | `luis@zencomanda.com` | `Caja123` | `CASHIER` |
| Refund cashier | `encargado@zencomanda.com` | `Encargado123` | `CASHIER`, `CASHIER_REFUND` |
| Delivery | `pedro@zencomanda.com` | `Reparto123` | `DELIVERY_FOOD`, `DELIVERY_TAPAS`, `DELIVERY_DRINKS` |
| Multi-role | `maria@zencomanda.com` | `Maria123` | `WAITER`, `CASHIER` |

Passwords require uppercase + lowercase + number.

### Running a single test

- Backend: `cd backend && npx jest <path-to-spec>`
- Frontend: `cd frontend && npx vitest run <path-to-test>`

## Production

```bash
npm run build    # builds backend + frontend
npm run start    # starts both in production mode
# or
pm2 start ecosystem.config.js
```

For containerized deployment see `deploy/coolify/README.md`. The recommended path uses the root `Dockerfile` with Nginx + supervisord. Required volumes: `uploads` → `/app/backend/uploads` and `certs` → `/app/backend/secure/certs`. Migrations run automatically at container startup.

## Related Instructions

- `frontend/AGENTS.md` — Next.js 16 warning.
- `deploy/coolify/README.md` — detailed Coolify deployment guide.
- `TECH_DEBT.md` — Auditoría de funcionalidades no usadas / mal implementadas (P0=P1>P2>P3).
