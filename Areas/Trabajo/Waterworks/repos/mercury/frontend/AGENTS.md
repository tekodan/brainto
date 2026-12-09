# AGENTS.md — magento-mercury-frontend

## Quick Commands

```
npm run local   # Dev server on port 80, requires sudo, binds to mercury.waterworks.com
npm run dev     # Standard next dev (no port 80, no host binding)
npm run build   # next build
npm run start   # next start
npm run lint    # next lint (next lint, no eslint config file exists)
```

- `prelocal` and `predev` both auto-run `npm install` before starting.
- `npm run local` needs `sudo` (port 80) and a hosts entry: `127.0.0.1 mercury.waterworks.com`.
- No test runner is configured. One test file exists (`VideoHeroSection.test.tsx`) but there is no jest/vitest config or test script in package.json.

## Architecture

**Next.js 14.2.5 App Router** — mixed JS/TS codebase (mostly `.js`, some `.tsx`).

### Multi-store i18n (URL-segment based)

- Stores: `us_en` (default), `uk_en`, `fr_fr`, `fr_en` — defined in `lib/storeConfig.js`.
- Routes are prefixed: `/us_en/product/ABC`, `/fr_fr/category/...`
- Middleware redirects bare paths to `/${DEFAULT_STORE}${path}`.
- Locale files: `locales/{us_en,uk_en,fr_fr,fr_en}.json`.
- Use `useTranslation()` hook from `lib/i18n.js` — supports nested keys (`t('header.account.login')`), fallback strings as 2nd arg, and param substitution (`t('hello', { name: 'John' })`).

### Routing flow (critical)

1. **`middleware.js`** intercepts all non-static requests.
2. Extracts store from first URL segment.
3. For store-prefixed paths, queries the **URL rewrite microservice** (`URL_REWRITES_URL`) to resolve Magento URLs → Next.js routes.
4. Paths listed in `appRouterPaths` array bypass the URL rewrite service and go directly to the App Router. **Adding a new Next.js page that conflicts with Magento URLs? Add it to `appRouterPaths` in middleware.js.**
5. Entity types resolved: `product`, `category`, `cms-page`, `custom`, `family`, `configurable`, `simple-product`.
6. Middleware injects `x-pathname` and `x-search` as **request headers** (not response headers) via `NextResponse.next({ request: { headers } })`. Server Components read these via `headers()`.

### Data layer

- **GraphQL gateway** at `GATEWAY_GRAPHQL_URL` (env: `http://mercury-gateway:3000/graphql`).
- `lib/graphqlClient.js` — all queries use `cache: 'no-store'` (no Next.js fetch caching).
- `.graphql` files are loaded via `graphql-tag/loader` webpack loader — import them directly.
- Queries live in `graphql/*.graphql`, service functions in `lib/fetch*.js`.

### Key directories

| Directory | Purpose |
|-----------|---------|
| `app/[store]/` | Store-scoped routes (product, cart, checkout, customer, search, etc.) |
| `app/[store]/(category-pages)/` | Category, family, tile-stone PLP pages (route group) |
| `app/[store]/(forms)/` | Form route group |
| `app/[store]/(landing-pages)/` | Landing page route group |
| `app/(store-specific-pages)/` | Store-specific homepages |
| `components/builder/` | Builder.io CMS components |
| `graphql/` | `.graphql` query files (webpack-loaded) |
| `lib/` | Service functions, GraphQL client, utilities |
| `hooks/` | React custom hooks |
| `actions/` | Server actions (logout, etc.) |
| `locales/` | i18n JSON files per store |

### Path aliases

- `@/*` → project root (tsconfig + jsconfig)
- `~` → project root (webpack alias in next.config.js)

## Toolchain Quirks

- **CSS modules are disabled** — custom webpack config in `next.config.js` restricts CSS module issuer to `_app` only. Regular SCSS imports work normally.
- **Sass**: `assets/scss/atoms` is in includePaths, `_mixins.scss` is auto-prepended to all SCSS files.
- **TypeScript**: `strict: false` in tsconfig. Mixed JS/TS — don't assume type safety.
- **No eslint config file** — `npm run lint` uses Next.js defaults.
- **No prettier config** — no formatting enforcement.
- **pnpm-lock.yaml exists** but the project uses `npm install` (scripts call npm, not pnpm).
- **Dockerfile uses Node 18 musl** (alpine), but CI build step uses `node:20` image.

## CI/CD (Bitbucket Pipelines)

- **Default branch**: builds + docker test build on every push.
- **Tag-based deploys**:
  - `v*.*.*` → build, docker push to ECR, deploy to **Dev**, optionally push `-rc` tag for staging
  - `v*.*.*-rc` → deploy to **Staging**, manual trigger for **Prod**
  - `v*.*.*-r` → deploy to **Prod**
  - `v*.*.*-infor` → deploy to **Infor** environment
- **`main` branch**: auto-tags from `package.json` version.
- **`fr` branch**: separate FR environment deploy.
- Deploy flushes Redis cache and uses Helm for Kubernetes deployments.

## SEO & Analytics

- **Advanced SEO metadata**: `lib/fetchAdvancedSeoMetadata.js` queries SEO microservice. Priority: `CUSTOM_URL` > `CATEGORY_TEMPLATE` > fallback. Non-blocking — failures don't break pages.
- **Hreflang**: generated dynamically in `app/layout.js` from SEO microservice `active_store_codes`. Excludes `/cart`, `/checkout`, `/customer`, `/search`.
- **Canonical URLs**: set via `x-pathname` header in root layout `generateMetadata`.
- **Analytics**: `@/lib/analytics` — event-driven GTM/GA4. Use `analytics.track('event_name', data)` or `useAnalytics()` hook. Debug: `localStorage.setItem('analytics_debug', 'true')`.
- **Cookie consent**: GDPR (EU stores opt-in) / CCPA (US store opt-out). `lib/consent/` and `components/consent/`. EU stores: `uk_en`, `fr_fr`, `fr_en`.

## Builder.io

- Visual CMS integration. Components in `components/builder/` with `.builder.ts` registration files.
- Homepage (`/`) uses Builder.io. Catch-all route `[...page]/page.tsx` handles dynamic Builder pages.
- API key in `.env`: `NEXT_PUBLIC_BUILDER_API_KEY`.

## Common Gotchas

- **Middleware headers**: `x-pathname` and `x-search` must be set as **request** headers (via `{ request: { headers } }`), not response headers. Server Components can't see response headers.
- **`generateMetadata` replaces, doesn't merge**: In Next.js 14, a page's `generateMetadata` completely overrides the parent layout's `alternates`. Pages with custom metadata must rebuild the full `alternates` object (canonical + hreflang).
- **Store-specific cookies**: Auth cookies are store-suffixed (`mercury_session_us_en`, `mercury_refresh_token_uk_en`). Middleware checks both global and store-suffixed variants.
- **Adding new App Router pages**: If a URL path could be resolved by the Magento URL rewrite service, add it to `appRouterPaths` in `middleware.js` or it will 404.
- **GraphQL caching disabled**: All GraphQL queries bypass Next.js fetch cache. Server-side caching is handled by a separate Redis cache service.

<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
