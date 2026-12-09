# AGENTS.md

## Project Overview

Brand identity, visual assets, and 3D logo tooling for **Honeycomb Studio** — a personal maker brand spanning two product lines: **Honeycomb Deco** (3D-printed home/desk items) and **Honeycomb Tech** (3D-printed Orange Pi/SBC enclosures, ESP32/Zigbee domotics, and portable solar power stations).

## Directory Structure

- `README.md` — Brand overview, product lines, color palette (`#F59E0B`/`#FFC107`, `#18181B`, `#FAF7F2`), and social media bio.
- `logov1.svg` — Primary vector logo (also referenced by other projects and the `svg-logo-3d` skill for embossing onto 3D-printed parts).
- `Black and Green Playful Studio Logo.png` — Source/reference raster logo.
- `svg_to_3d_layers.py` — Python script that rasterizes `logov1.svg` with `rsvg-convert`, vectorizes masks with `potrace`, and extrudes a 2-layer smooth binary STL (`0.0–0.6 mm` hexagon base, `0.6–1.4 mm` raised details).
- `logov1_3d.stl` — Generated 3D-printable logo STL (48 mm target size).
- `assets/concepts/` — Concept assets directory (currently empty).

## Tech Stack & Developer Commands

Requires system binaries `rsvg-convert` (librsvg) and `potrace`, plus Python packages `numpy` and `Pillow`:

```bash
python3 svg_to_3d_layers.py
```

## Conventions & Gotchas

- **SVG/STL paths in `svg_to_3d_layers.py`:** The `if __name__ == "__main__":` block points to `/home/ronin/projects/personal/honeycomb/logov1.svg` and `/home/ronin/projects/personal/honeycomb/logov1_3d.stl` (or pass custom paths via `build_logo_stl(...)`).
- **Cross-project dependency:** `logov1.svg` is used for embossing in other maker projects (e.g., `solar_power_box`). Keep its filename and geometry stable unless intentionally updating the brand mark.
- **Temporary files:** `svg_to_3d_layers.py` writes intermediate files under `/tmp/` (`/tmp/logov1_render_1200.png`, `/tmp/logo_base.*`, `/tmp/logo_det.*`).
- **Gitignored files:** `.playwright-mcp/` is present locally; keep `.env` and scratch files out of Git.
- **Language:** Brand copy and documentation are in Spanish.

## Brand Strategy & Trademark Status (SIC)

- **Single-brand architecture:** **Honeycomb Studio** is **one single brand** (one Instagram/catalog/identity) organized internally into two product collections — **Honeycomb Deco** (planters, jewelry boxes, modular organizers, home/desk gadgets) and **Honeycomb Tech** (OPi/SBC enclosures, ESP32/Zigbee domotics, portable solar power stations). Do not split them into two separate brands.
- **Naming rationale:** Chose **Honeycomb Studio** over *Maker* (too workshop-focused for decor buyers), *Store* (sounds like a generic reseller), and *& Co* (weak for solar/electronics) because *Studio* bridges design + engineering and signals original fabrication.
- **SIC (SIPI) clearance (`*honeycomb*`):** Only 1 registration exists in Colombia (`HONEYCOMB`, Exp. `02091201`, Registered, **Class 11** — faucet aerators). Target Nice Classes **9** (electronics/domotics/solar), **20/21** (planters/organizers), **35** (retail), and **40/42** (3D printing/design) are clear. Run an additional phonetic search before formal SIC filing.
- **Logo origin & 3D pipeline:** The final playful rounded-hexagon + bee mark was created by the user in Canva (refined with spaced `studio` typography and clean bee stinger), exported to `logov1.svg`, and converted via `rsvg-convert` (`1200×1200`) + `potrace` in `svg_to_3d_layers.py` to avoid pixelation and support multi-color filament swaps on a 0.4 mm nozzle.

## Open Next Steps

- Export clean transparent and dark-background PNGs of the final logo for stickers, packaging, and social profiles.
- Build a simple web catalog with WhatsApp order links and pricing/margin templates for both Deco and Tech lines.
