# AGENTS.md

## Project Overview

3D-printable modular enclosure design for a portable **12V solar power station** (built for printing on a Prusa MK3S bed, `250 × 210 × 210 mm`). Houses a 12V Gel battery (`180 × 165 × 75 mm`), a 20A PWM solar charge controller (`160 × 70 mm` screw centers), a 500W inverter (`113 × 152 × 58 mm` + `52 mm` rear terminals), and a 12V female car socket (`Ø 24.5 mm`, `25.0 mm` cutout). Includes three design iterations (v1 at root, `v2/`, and `v3/`).

## Directory Structure

- **v1 (root — stacked all-in-one box, `196 × 218 × 150.2 mm`):**
  - `solar_power_box.scad` — Parametric OpenSCAD model (`parte` variable: `"todo"`, `"base"`, `"bandeja"`, `"tapa"`, `"manija"`).
  - `generate_stl.py` — Pure-Python STL mesh generator (standard library only: `math`, `os`, `struct`).
  - `01_base_bateria.stl`, `02_bandeja_central_inversor.stl`, `03_tapa_superior.stl`, `04_manija_reforzada.stl` — Exported v1 STL parts.
  - `como_quedo.jpg`, `manual_armado.jpg` — Build reference photos.
- **`v2/` (modular compact electronics box `212 × 124 × 104 mm` + separate battery tray `188 × 173 × 22 mm`):**
  - `v2/generate_stl_v2.py` — Pure-Python STL generator with Honeycomb SVG lid emboss.
  - `v2/01_modulo_electronica.stl`, `v2/02_tapa_ventilada.stl`, `v2/03_manija_reforzada.stl`, `v2/04_bandeja_bateria_desmontable.stl`.
  - `v2/como_quedo_v2.jpg`, `v2/como_quedo_v2_lado_derecho.jpg` — v2 build photos.
- **`v3/` (refined modular electronics box `216 × 136 × 104 mm` with extra cable/screw clearance + battery tray):**
  - `v3/generate_stl_v3.py` — Pure-Python STL generator (adds +4 mm width and +12 mm depth for PWM screws, inverter stop, and cables; includes Honeycomb SVG lid emboss).
  - `v3/01_modulo_electronica.stl`, `v3/02_tapa_ventilada.stl`, `v3/03_manija_reforzada.stl`, `v3/04_bandeja_bateria_desmontable.stl`.

## Tech Stack & Developer Commands

All Python generators use only the Python standard library (no external pip dependencies):

```bash
# Regenerate v1 STLs (root)
python3 generate_stl.py

# Regenerate v2 STLs
python3 v2/generate_stl_v2.py

# Regenerate v3 STLs (latest revision)
python3 v3/generate_stl_v3.py
```

## Conventions & Gotchas

- **SVG logo dependency in `v2/generate_stl_v2.py` and `v3/generate_stl_v3.py`:** Both call `add_svg_emboss(..., "/home/ronin/projects/personal/honeycomb/logov1.svg", ...)` pointing to the sibling `honeycomb` repo.
- **Prusa MK3S bed orientation (v1):** At `196 × 218 mm`, v1 requires rotating 90° in PrusaSlicer to fit the `250 × 210 mm` bed (`v2` and `v3` fit directly without rotation).
- **Edit source scripts, not STLs:** Always modify dimensions (`BOX_W`, `BOX_D`, `BOX_H`, `WALL = 3.2`, `TOL = 0.4`, etc.) in the `.py` or `.scad` files and regenerate the binary STLs.
- **Language:** Comments, filenames, and documentation are in Spanish.

## Design Evolution & Real-World Build Lessons

- **`v1` → `v2` (Modular split):** `v1` stacked the battery underneath the inverter (`196 × 218 × 150.2 mm`, battery bay tuned to `77.0 mm` internal height with 2 mm EVA foam padding). `v2` moved the battery outside onto a detachable strap-down tray (`04_bandeja_bateria_desmontable.stl`), halving electronics-box height and printing time.
- **`v2` physical print → `v3` fixes:** `v2` was printed in grey PETG and assembled; real build testing surfaced 4 issues resolved in `v3/`:
  1. **PWM lower screw clearance:** `v2` was too tight to fasten the bottom two PWM screws; `v3` increased depth (`124 → 136 mm`) and shifted the inverter 8 mm back.
  2. **External rear binding posts:** Replaced the rear square slot (half-blocked by the inverter in `v2`) with **4× `Ø 12.0 mm` rear binding posts** in the right-hand terminal zone (2 lower battery `+/-` at `z = 26 mm`, 2 upper solar panel `+/-` at `z = 66 mm`, `28 mm` apart) so battery and panel disconnect externally without opening the box.
  3. **Inverter longitudinal stops:** Added 2 internal vertical stops at `x = 155.7 mm` to keep the inverter from sliding into the rear terminal bay.
  4. **Consolidated left-side outputs + socket cradle:** Moved the 12V car socket (`Ø 25.0 mm`) to the left wall above the inverter (all user-facing ports on one side) and added a `46 mm` internal U-cradle so the socket cannot push inward.
- **Lid & handle fixes (applied to both `v2` and `v3`):** Handle feet extended to `148 mm` span (`±52 mm` hole centers) so pillars clear M5 washers; lid centering lip trimmed to `2.5 mm` so corner M4 holes are unobstructed; corner pilot holes widened from `3.4 mm` to `3.6 mm` for smooth M4 threading in PETG; Honeycomb 2-layer embossed logo (`42.6 × 48.0 mm`, `1.4 mm` relief) centered on the lid.

## Print Settings, Hardware BOM & Product Context

- **Material:** Print in **PETG** (or ABS/ASA) — avoid PLA due to 500W inverter heat.
- **PrusaSlicer profiles (MK3S):** Base/enclosure at `0.30 mm DRAFT` (or `0.20 mm QUALITY`), **4 perimeters** (solid `3.2 mm` walls), `20–25%` Gyroid infill, no supports. Lid/tray at `0.20 mm QUALITY`. Handle printed **on its side** with **5–6 perimeters** and `40–50%` Gyroid infill.
- **Fasteners (stainless preferred):**
  - Handle → Lid: `4× M5×16–20 mm` + `8×` wide M5 washers + `4×` M5 nyloc nuts.
  - Lid → Box: `4× M4×16 mm` + `4×` M4 washers (threads directly into `3.6 mm` PETG posts).
  - PWM → Front wall: `4× M4×12–16 mm` (max `16 mm`).
  - Extras: `1× PG9` gland (`Ø 16 mm`, `v1`/`v2`), `4×` binding posts (`v3`), zip ties, `2 mm` EVA foam.
- **Commercialization (Honeycomb Tech, Pasto):** Built as a repeatable product; full kit BOM (including `~$130k COP` battery) is `~$525k–560k COP`, targeting `$780k–830k COP` retail (+45–50% margin).
