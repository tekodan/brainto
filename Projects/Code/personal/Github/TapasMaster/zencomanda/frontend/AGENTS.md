<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

Next.js 16.2.6 + React 19 has breaking changes from older versions. Read
`node_modules/next/dist/docs/` before writing any frontend code. Heed
deprecation notices.
<!-- END:nextjs-agent-rules -->

See root `../AGENTS.md` for commands, architecture, and testing instructions.

# Frontend conventions (ZenComanda)

## Stack reminder

- Next.js **16.2.6** + React 19. The Next.js you trained on may not be this one — verify before writing new code.
- `'use client'` ONLY when required: `useState`/`useEffect`/`useReducer`, browser APIs, event handlers, or hooks that need any of those.
- TanStack Query for most reads; React Query mutations live in feature hooks (`useOrderActions` etc.).
- Zustand for the auth store ONLY (`@/lib/store`). Consume with selectors: `useAuthStore((s) => s.user)`.

## Architecture: layers

```
src/
  app/         → routing only; pages compose hooks + components
  components/  → presentational + role-grouped UI; no direct api.* calls
  hooks/       → custom hooks (data, state machines, side-effects)
  lib/         → pure utils (api, error, format, roles, store, swal)
```

New code MUST follow these layers. UI components never import `api`; data fetching lives in hooks.

## Type safety

- **NEVER use `any`.** Use `unknown` in catches and narrow with `getApiErrorMessage(err)` from `@/lib/error`.
- ALL domain types come from `@zencomanda/shared`. Do not redefine them in `lib/*-types.ts`.
- `Admin*` types are an exception (admin endpoints aren't in shared yet). Keep them in `lib/admin-types.ts` and validate against Zod before adding a new one.
- Role names: do not hardcode `['ADMIN','WAITER',...]` arrays; import the enum or constant from `@/lib/roles`.

## Error handling

- Every catch is `catch (err)` — no `: any`.
- Always surface messages with `getApiErrorMessage(err, 'Fallback')`.
- `lib/api.ts` already throws `ApiError`; do NOT re-narrow manually.
- Never use `console.error` as a substitute for user-facing error handling. Toast or inline error state.

## Data fetching

- Use `@/lib/api` (axios). NEVER hardcode a URL string in a component.
- For simple reads: prefer TanStack Query. See `useTables`, `useCashReport` for the pattern.
- For mutations: feature hooks (`useOrderActions`, `useCancelItem`, `usePreBill`).
- Custom data hooks go in `src/hooks/`.
- Fetching patterns in `useState + useEffect + try/catch` are FORBIDDEN in new code. Migrate legacy pages to `useQuery` when you touch them.

## State

- Auth state: `useAuthStore((s) => s.field)` only. No destructuring.
- For local UI state (modals, form drafts, transient flags): `useState` inside the owning component.
- Lift to a custom hook only when 2+ components need to coordinate the state.
- Avoid `useReducer` for trivial cases.

## Auth

- Middleware (`proxy.ts`) validates the JWT cookie.
- Pages need a UX-side redirect only: `useRequireRole('ADMIN' | 'WAITER' | 'KITCHEN' | 'CASHIER' | 'DELIVERY')` from `@/hooks/useRequireRole`.
- NEVER inline the `if (!user) → /login, if (!roles) → /seleccionar-rol` pattern; the hook handles all edge cases (persisted-state flash, role mismatch).

## WebSocket

- Backend lives at `/events` namespace. Event names: `@/lib/events` (`WS_EVENTS`).
- Reuse `useSocket()` from `@/hooks/useSocket`. NEVER instantiate a second `io()` client.
- Listeners are cleaned up on unmount; if a hook subscribes to an event, capture the handler reference and pass it to `socket.off(event, handler)` — calling `socket.off(event)` without args clears ALL listeners for that event and breaks sibling hooks.

## Files & naming

- Components: `PascalCase.tsx`, named export preferred.
- Hooks: `useXxx.ts`, default export or named.
- Pure utils: `camelCase.ts`, named exports.
- One component per file. No `index.tsx` barrels except `components/ui`.
- When extracting a sub-component from a god component, prefer splitting files over inlining.

## Styling

- Tailwind 4 utility classes; design tokens live in `globals.css` (`--brand-*`, `--surface-*`).
- Status colors and labels live in `lib/constants.ts` (`ITEM_STATUS`, `TABLE_STATUS`, `PAYMENT_METHOD`, etc.) — do not hardcode in components.
- Format EUR/date with helpers in `lib/format.ts` (`formatEUR`, `formatDateTime`, `formatDate`, `formatTime`).

## Tests

- File: `<thing>.test.ts(x)` next to the thing.
- Use `vi.mock('@/lib/api')` for API mocking.
- Mock `useAuthStore` so it accepts an optional selector: `(<T,>(selector?: (s: typeof state) => T) => selector ? selector(state) : state)`. Both call shapes must work.
- Test name: `it('does X when Y')`.

## Don'ts

- No `console.log` in production code.
- No `moment`, `lodash`, or other heavy general-purpose libs.
- No new top-level dependencies without a clear case listed in `../TECH_DEBT.md`.
- Do NOT add `/data` (`src/data/`) yet — that's Oleada 2.
- Do NOT split `OrderPanel.tsx` in this branch — wait for Oleada 3 (data layer first).
