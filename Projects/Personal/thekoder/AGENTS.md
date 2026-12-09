# AGENTS.md

## Project Overview

Personal brand identity and logo asset repository for **Daniel Álvarez — AI Developer** (`thekoder`). Contains the master vector SVG logo and multiple raster JPG explorations/variants.

## Directory Structure

- `logo-daniel-alvarez.svg` — Clean master vector logo (`460 × 110` viewBox): Merkabah / isometric cube icon (outer hexagon `#0F172A`, upward triangle `#3B82F6`, downward triangle `#0F172A`, center node `#3B82F6`) paired with `"DANIEL ÁLVAREZ"` (`#0F172A`) and `"AI DEVELOPER"` (`#64748B`) typography (`Inter` / `Space Grotesk`).
- `logo-daniel-alvarez.jpg`, `logo-daniel-alvarez-minimal.jpg`, `logo-daniel-alvarez-polished.jpg`, `logo-daniel-alvarez-pro.jpg`, `logo-daniel-alvarez-bespoke.jpg` — Full-name visual explorations.
- `logo-dani-alvarez.jpg`, `logo-dani-alvarez-bespoke.jpg` — Short-name (*Dani Álvarez*) visual explorations.
- `README.md` — Spanish overview of the brand assets and palette.

## Brand Palette (`logo-daniel-alvarez.svg`)

- **Primary Dark (Slate 900):** `#0F172A`
- **Accent Blue (Blue 500):** `#3B82F6`
- **Secondary Muted (Slate 500):** `#64748B`
- **Typography:** `Inter`, `'Space Grotesk'`, system sans-serif.

## Conventions & Gotchas

- **Asset-only repository:** No build system, package manager, or test suite.
- **Non-destructive edits:** When creating new logo iterations or exports (e.g., transparent PNG, dark-mode SVG, favicon), save them as new files rather than overwriting `logo-daniel-alvarez.svg` unless explicitly requested.
- **Gitignored files:** `.playwright-mcp/` is excluded in `.gitignore`.
- **Language:** Documentation is in Spanish.

## Brand Positioning & Naming Decisions

- **Handle vs. real-name split:** Evaluated `thecoder` (too generic, poor SEO/availability), `thekoder` (distinctive, links to `tekodan`), `dekoder` (checked in SIC SIPI: **0 results**; note phonetic `decoder` in Class 42 if ever registering), and **`tekodan`** (the user's existing handle: *tek* = tecnología + *dan* = Daniel).
- **Final decision:** **Keep `tekodan`** as the zero-friction technical handle across existing accounts (GitHub, email, etc.) and pair it with his real name as the visible professional identity (**Daniel Álvarez** / **Dani Álvarez — AI Developer**, e.g. `Daniel Álvarez — tekodan`). Use full name for LinkedIn/CV/contracts and `tekodan` for code/handles.

## Visual Direction & Logo Evolution

- **Preferred aesthetic:** Moved away from the early slate/blue vector draft (`logo-daniel-alvarez.svg`) toward an **ultra-minimalist monochrome Linear/Vercel style** (`#09090B` matte black background, `#FAFAFA` crisp white isometric cube with a subtle negative-space Merkabah diamond cut, no glows/gradients).
- **Typography preference:** Neutral sans-serifs (Inter/Helvetica) felt too generic/default; the user prefers **bespoke architectural geometric display lettering** (Clash Display / Syne vibe) in lowercase (`dani álvarez` / `daniel álvarez`) paired with uppercase spaced `AI DEVELOPER`.
- **Preferred variant:** **`dani álvarez`** (`logo-dani-alvarez-bespoke.jpg`) balances the cube's visual weight better than the longer `daniel álvarez` (`logo-daniel-alvarez-bespoke.jpg` / `logo-daniel-alvarez-polished.jpg`).

## Open Next Steps

- Vectorize the preferred `dani álvarez` bespoke monochrome direction into a clean master SVG (dark & light variants + square icon for avatar/favicon).
- Build a concise one-page developer portfolio uniting `Dani Álvarez` (`tekodan`) and key projects.
