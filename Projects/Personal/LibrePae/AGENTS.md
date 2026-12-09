# AGENTS.md

## Project Overview

**PAE Libre** — citizen oversight (veeduría ciudadana) platform for the Programa de Alimentación Escolar (PAE) of Gobernación de Nariño, Colombia. Modern rewrite of GANAPAE (2017) with a public web portal, admin dashboard, Telegram bot, and AI/RAG assistant.
- **Monorepo**: `pnpm` (`pnpm@10.33.2`, workspaces in `pnpm-workspace.yaml`), Node.js >= 20.
- **Backend (`apps/api`)**: NestJS 10 (`@nestjs/core ^10.4.15`), Prisma 6, PostgreSQL 16, grammY (Telegram), LangChain + ChromaDB (Ollama or OpenRouter), PDFKit, ExcelJS, Swagger.
- **Frontend (`apps/web`)**: Next.js 15 (`15.1.3`, App Router), React 19, Tailwind CSS 3, Radix UI, Zustand, Recharts, Leaflet.
- **Shared (`packages/shared`)**: Shared Zod schemas, enums, and seed helpers (`@paelibre/shared`).

## Directory Structure

```text
LibrePae/
├── apps/
│   ├── api/
│   │   ├── prisma/           # schema.prisma, migrations/, seed.ts
│   │   ├── src/
│   │   │   ├── common/       # guards (JWT, Roles), decorators, ZodValidationPipe
│   │   │   ├── config/       # configuration.ts
│   │   │   ├── prisma/       # PrismaModule / PrismaService
│   │   │   └── modules/      # ai, alerts, auth, catalogs, dashboard, documents,
│   │   │                     # health, reports, telegram, uploads, users
│   │   └── test/             # e2e tests (alerts-lifecycle, alerts-uploads, app)
│   └── web/
│       ├── app/              # Public pages (denunciar, seguimiento, documentos, acerca,
│       │                     # preguntas, contacto) + admin/ (login, alertas, categorias,
│       │                     # documentos, usuarios)
│       ├── components/       # AiChat, PublicNav, ToastViewport
│       └── lib/              # api.ts, stores/ (auth-store, toast-store)
├── packages/shared/          # @paelibre/shared — Zod schemas, enums, vitest unit tests
├── infra/                    # docker-compose.yml, api.Dockerfile, web.Dockerfile
├── dev.sh                    # Helper script: ./dev.sh [dev|start|stop|status|logs]
└── PLAN.md                   # Architecture & roadmap reference
```

## Architecture Notes

- **Hexagonal `alerts` domain**: Both the web form (`adapters/in/http/`) and the Telegram bot (`adapters/in/telegram/telegram-alert.wizard.ts`) create alerts through the single `CreateAlertUseCase` (`application/`) via `AlertWritePort` (`domain/ports/`). Changes to `packages/shared/src/schemas.ts` propagate to both channels.
- **Shared package must be built first**: `apps/api` and `apps/web` import compiled artifacts from `packages/shared/dist`. Run `pnpm --filter @paelibre/shared build` after editing `packages/shared`.

## Developer Commands

```bash
# Install & build shared package
pnpm install
pnpm --filter @paelibre/shared build

# Start PostgreSQL (and optional test DB)
pnpm infra:up                                           # docker compose -f infra/docker-compose.yml up -d
docker compose -f infra/docker-compose.yml up -d postgres

# Database migrations & seed
pnpm db:migrate                                         # prisma migrate dev (CHECKPOINT_DISABLE=1)
pnpm db:seed                                            # tsx prisma/seed.ts
pnpm db:studio

# Run apps
pnpm dev                                                # api + web in parallel
./dev.sh dev                                            # start with hot reload (API :4001, Web :3000)
./dev.sh status | stop | logs

# Quality checks
pnpm typecheck
pnpm lint
pnpm format

# Tests
pnpm --filter @paelibre/shared test                     # Vitest unit tests
pnpm --filter @paelibre/api test                        # Jest unit tests

# E2E tests (requires postgres-test on port 5433)
docker compose -f infra/docker-compose.yml up -d postgres-test
cd apps/api
DATABASE_URL="postgresql://pae:paelibre@localhost:5433/paelibre" ./node_modules/.bin/prisma migrate deploy
DATABASE_URL="postgresql://pae:paelibre@localhost:5433/paelibre" npx jest --config ./test/jest-e2e.json --runInBand
```

## Config & Environment

- Copy `apps/api/.env.example` to `apps/api/.env` (never commit `.env`).
- Key env vars:
  - `DATABASE_URL` — PostgreSQL connection string
  - `API_PORT` (example `3001`, `dev.sh` uses `4001`), `API_PREFIX` (`api/v1`), `CORS_ORIGINS`
  - `JWT_ACCESS_SECRET`, `JWT_ACCESS_EXPIRES`, `BCRYPT_ROUNDS`
  - `TELEGRAM_BOT_TOKEN`, `TELEGRAM_SECRET_TOKEN`, `TELEGRAM_WEBHOOK_URL`, `TELEGRAM_ADMIN_CHAT_ID`
  - AI/RAG: `AI_PROVIDER` (`ollama` | `openrouter`), `OLLAMA_URL`, `OLLAMA_MODEL`, `OLLAMA_EMBEDDING_MODEL`, `CHROMA_URL`, `OPENROUTER_API_KEY`
- Default seeded admin: `admin@paelibre.local` / `Admin1234!` (change in non-local environments).
- Swagger UI: `http://localhost:<API_PORT>/docs`.

## Gotchas

- **Port mismatch**: `apps/api/.env.example` sets `API_PORT=3001`, while `dev.sh` and `README.md` reference port `4001`. Check `apps/api/.env` and `apps/web/lib/api.ts` so both agree.
- **Prisma CLI network hang**: If `npx prisma` hangs checking checkpoints, use `./node_modules/.bin/prisma` with `CHECKPOINT_DISABLE=1` (already wired into `apps/api/package.json` scripts).
- **Uploads directory**: User attachments are saved to `apps/api/uploads/` (gitignored, max 5 MB).
- **Spanish domain**: UI, radicado format (`PAE-YYYY-NNNNN`), alert states (`SIN_ATENDER`, `EN_ATENCION`, `FINALIZADA`), and Ley 1581/2012 privacy rules are all in Colombian Spanish.
- **Legacy code**: `old/` holds the archived 2017 GANAPAE repository (gitignored); do not modify it.
- **Ollama runs on the host, not Docker**: Local Ollama already binds `:11434`, so `infra/docker-compose.yml` runs `chromadb:8000` only. When switching embedding providers (`ollama` ↔ `openrouter`), re-run `POST /ai/sync` (admin) to re-index ChromaDB from Postgres.
- **LangChain ESM in Jest**: `apps/api/jest.config.*` is configured to transform LangChain ESM dependencies under `pnpm`; keep those transform patterns intact when updating Jest config.

## Historical Decisions & Roadmap

- **Stack decision (NestJS vs. Django)**: Evaluated migrating to Django to reduce complexity, but deliberately kept **NestJS + Next.js + Hexagonal Architecture** (clear ports/interfaces and domain separation) while **dropping Turborepo** in favor of plain `pnpm` workspaces, keeping simple JWT auth, and retaining multi-role user groups for future expansion.
- **AI / RAG Module (Phase 1 live)**: `apps/api/src/modules/ai/` implements LangChain + ChromaDB RAG with switchable `AI_PROVIDER` (`ollama` local `baudi:latest` + `snowflake-arctic-embed:m` vs. `openrouter`). Exposes `POST /ai/chat` (powers floating `AiChat.tsx` widget + Telegram `menu:faq`), `POST /ai/feedback` (👍/👎 saves verified corrections into Chroma), and `POST /ai/sync` (admin re-index from `knowledge_base` + `Document.content`).
- **Baseline Public Indicators (`apps/web/app/page.tsx`)**: Four KPI cards (`Total alertas: 1554`, `Escalados: 1274`, `No escalados: 280`, `Instituciones: 2106`) hold historical baseline totals intended to be summed with live DB counts once a public `/dashboard/public-indicators` endpoint is exposed (`/dashboard/stats` currently requires auth).
- **Pending Roadmap**:
  - **Open Data (`modules/open-data`)**: Domain-governed anonymized public export (`GET /open-data/alerts`, `/alerts/csv`, `/stats`) using `openDataAlertSchema = alertDomainSchema.pick(...)` in `@paelibre/shared` so Zod `parse()` structurally prevents Ley 1581 PII leaks (`reporterName/Phone/Email`, `address`, `imageUrl`).
  - **AI Phase 2**: Automatic alert categorization, summarization, feedback-loop tuning, and email notifications.
  - **Institutions catalog**: Import the official audited institutions list once supplied.
