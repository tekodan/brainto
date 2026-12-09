# AGENTS.md

## Project Overview

Root workspace repository (**TapasMaster**) housing three related initiatives:
1. **`zencomanda/`** — Full-stack POS system for a tapas bar (**NestJS 11** + **Next.js 16 / React 19** + **PostgreSQL 16**, npm workspaces: `backend`, `frontend`, `shared`, **Node 20**).
2. **`zencomanda-website/`** — Promotional SSR landing page (**Astro 6** + `@astrojs/node` standalone + **Tailwind CSS v4** + ES/EN i18n + Zod/Nodemailer `/api/demo`, **Node >= 22.12**).
3. **`docs/`** — Architecture & executable specs (`01-rooms.spec.md` through `11-pos.spec.md`) for **Guiau**, a hexagonal NestJS + React/Vite PWA hospitality management thesis project (`zen-guiaur/` is currently an empty stub).

## Directory Structure

```text
TapasMaster/
├── zencomanda/             # POS app — READ zencomanda/AGENTS.md before editing!
│   ├── backend/            # NestJS 11, Prisma, Jest, Socket.IO (/events)
│   ├── frontend/           # Next.js 16, React 19, Vitest
│   ├── shared/             # Shared workspace package
│   ├── docker-compose.yml  # PostgreSQL 16 only (no Redis)
│   └── AGENTS.md           # Detailed POS instructions & critical gotchas
├── zencomanda-website/     # Astro 6 SSR marketing site (see zencomanda-website/README.md)
│   ├── src/                # pages/, components/, i18n/ (es.json, en.json), pages/api/demo.ts
│   └── Dockerfile          # Multi-stage node:22-alpine for Coolify
├── docs/                   # Guiau thesis docs (ARCHITECTURE.md, PLAN.md, specs/)
└── zen-guiaur/             # Placeholder directory (no app code yet)
```

## Developer Commands

### ZenComanda POS (`cd zencomanda`, Node 20)

```bash
npm run db:up               # Start PostgreSQL container
npm run db:migrate          # Prisma migrate dev
npm run db:seed             # Seed DB
npm run dev                 # Run backend (:3001) + frontend (:3000)

# Tests
cd backend && npm test                                     # Backend Jest unit tests
cd frontend && npx vitest run                              # Frontend Vitest tests
cd backend && npx prisma migrate reset --force && npm run seed && npm run test:e2e
```

### ZenComanda Website (`cd zencomanda-website`, Node >= 22.12)

```bash
npm install
npm run dev                 # Astro dev server at http://localhost:4321
npm run build               # Standalone Node SSR build
```

## Config & Environment

- **ZenComanda POS**: Copy `zencomanda/backend/.env.example` → `zencomanda/backend/.env`. Enforced by `backend/src/config/config.validation.ts` (`DATABASE_URL`, `JWT_SECRET`, `ACCESS_TTL`, `REFRESH_TTL`, `CORS_ORIGIN`, `COMPANY_CERT_ENCRYPTION_KEY`, etc.). Production frontend builds require `NEXT_PUBLIC_API_URL` and `NEXT_PUBLIC_WS_URL`.
- **ZenComanda Website**: Copy `zencomanda-website/.env.example` → `zencomanda-website/.env` (`PUBLIC_SITE_URL`, `BACKEND_URL`, optional `SMTP_*`, `PORT=3002`).

## Gotchas

- **Always read `zencomanda/AGENTS.md`** before making changes inside `zencomanda/` — `zencomanda/README.md` is stale, Next.js 16 has breaking APIs, and Socket.IO is mounted manually in `backend/src/main.ts` (do not re-add `SocketIoAdapter`).
- **Node version split**: `zencomanda/` targets **Node 20**, while `zencomanda-website/` (Astro 6) requires **Node >= 22.12**.
- **E2E tests mutate the DB**: In `zencomanda/`, always run `prisma migrate reset --force && npm run seed` before `npm run test:e2e`.
- **Stray tooling artifacts at repo root**: `.aider.*` history files and empty `--commit-prefix=code(ai): ` files exist in the root and `zen-guiaur/`; ignore them unless asked to clean up.
- **Nested repo git boundary**: `zen-guiaur/` (formerly `guiau-zen/`) has no `.git` of its own and currently inherits the parent `TapasMaster` repo; run `git init` inside it if isolating Guiau as a standalone repository.

## Historical Decisions & Roadmap

- **POS vs. Guiau vs. Website**:
  - `zencomanda/` is the active POS (evaluated keeping **Next.js 16 + React 19** at 7.5/10 vs. migrating to Angular; decided to stay on Next.js and clean up frontend debt).
  - `zencomanda-website/` is the Astro 6 SSR promotional site targeting Spain & Colombia hospitality markets (Zen brand line).
  - `docs/` + `zen-guiaur/` hold the spec-driven **Guiau** hospitality rewrite.
- **ZenComanda Backend Architecture**:
  - **SOLID refactor**: `InvoicesService` is a thin facade over 5 SRP sub-services + `invoice.factory.ts`; `OrdersService` is split across `OrderCreationService`, `OrderLifecycleService`, `OrderCloserService`, `BillRequestService`, `ItemStateMachineService`, and `TableFreeingService`.
  - **Auth & PIN**: Split into `LoginService` (supports numeric PIN login via `POST /auth/login-pin` with 4-attempt / 5-min lockout) and `TokenService` (unique `jti` on refresh tokens to prevent same-second collisions). `JwtStrategy` reads the `access_token` cookie first, falling back to `Bearer`.
  - **Hexagonal ports (partial)**: 9 repository port interfaces (`IOrderRepository`, `IInvoiceRepository`, `IShiftRepository`, etc.) + `IUnitOfWork` exist, though currently only `IEventPublisher` and `IOrderRepository` are actively injected.
  - **Shifts & Spanish cash reports**: `Shift` model auto-attaches to orders/invoices and backs `GET /reports/cash-x`, `cash-y/:shiftId`, and `cash-z?date=`.
- **ZenComanda Frontend Conventions**:
  - Waiter UI switches between a desktop/tablet split layout (product selector right, comanda left) and a mobile layout; modals/toasts use SweetAlert2 (`lib/swal.ts`, `useDialogs`) instead of native `alert()`/`confirm()`; error/currency helpers live in `lib/error.ts` (`getApiErrorMessage`) and `lib/format.ts` (`formatEUR`).
  - Waiters can soft-delete `PREPARING`/`READY` items after `BILL_REQUESTED` (requires PIN + reason); `useOrder` guards resets with `useRef` so re-renders with the same `orderId` do not clear items.
- **VeriFactu & Pending Roadmap**:
  - **Hash chain invariant**: VeriFactu `previousHash` (derived from prior `aeatStatus: 'SENT'` invoices) is computed at **invoice creation**, not at payment—deferring reporting to payment would break legal hash ordering if tables are freed out of sequence.
  - **Tracked debt & future specs**: See `zencomanda/TECH_DEBT.md` (17 P0–P3 items: VeriFactu PROD 501 stub, cert passphrase channel, missing UIs for Certificates/Series/Outbox/Rectify), `docs/spec/verifactu-correccion-errores.md`, planned Caja/VeriFactu microservice split (`backend-caja` on `:3002` via Postgres Inbox/Outbox, no Redis), and frontend cleanup (`OrderPanel.tsx` god component + migrating 14 admin pages from `useState+useEffect` to TanStack Query).
