# AGENTS.md

## Project Overview

Rebranding, trademark research, and legal-viability workspace for a Colombian family/friends craft brewery (3+ years operating as *M'Pache* / *Mapache*, slogan *"La pola para bandidos"*, viking raccoon engraved illustration). Because `MAPACHE` is blocked in Nice Class 32 by the registered trademark `REY MAPACHE` (`SD2017/0016961`), this repository documents SIC (SIPI) searches, brand strategy, and transition planning ahead of INVIMA registration.

## Directory Structure

- `README.md` — Brewery context, brand constraints, and index of documentation.
- `docs/investigacion-marcas-sic.md` — Real SIC SIPI search findings in Class 32 (`*MAPACH*`, `*BAND*`, `*RAK*`, `*VARK*`).
- `docs/ideas-y-estrategia-marca.md` — Creative routes, shortlisted names, logo-preservation strategy, and rebranding transition plan.
- `.agents/skills/viabilidad-marca-sic/SKILL.md` — Local project skill defining naming rules and the exact Playwright workflow to query Colombia's SIC SIPI portal (`https://sipi.sic.gov.co/sipi/Extra/`).

## Local Skill & Workflow

**Before proposing names or checking trademark availability**, read `.agents/skills/viabilidad-marca-sic/SKILL.md`. Key rules:
- **Zero phonetic variations of *Mapache*** (SIC rejects phonetic similarity).
- **Preserve the visual DNA** (viking raccoon illustration + *"La pola para bandidos"* slogan) so the brand retains 3 years of recognition.
- **Avoid saturated generic terms** in Class 32 (`BERSERKER`, `VIKING`, `VALHALLA`).
- **SIPI searches via Playwright:** Always search with wildcards (`*ROOT*`) in Class `32` first (and Classes `33` and `43` for finalists), wait 8–10 seconds for ASP.NET postbacks, and cross-check finalists with web search (`"<name>" cerveza OR cerveceria colombia`), RUES, and social handles.

## Conventions & Gotchas

- **Strict anti-CAPTCHA rule:** If the SIC SIPI portal displays a CAPTCHA or human-verification challenge, **stop immediately** and ask the user to solve it manually. Never attempt to bypass or solve it.
- **INVIMA vs. SIC:** INVIMA regulates food/beverage safety and labeling, not trademark ownership; SIC filing should happen before printing final labels (check SIC Mipyme/entrepreneur fee discounts).
- **No build/test pipeline:** This is a documentation and research repository. `.playwright-mcp/` is gitignored.
- **Language:** All documentation and analysis are written in Spanish.

## Naming Decisions & SIC Research Summary

- **Blocking mark (`*MAPACH*`, Class 32):** `REY MAPACHE` (`SD2017/0016961`, Cert. `604957`, `URBAN BEER & CIDER S.A.S`, valid through `2027-10-11`) is registered as a **word mark (no figurative label)**, and `MAPACHE beer COMPANY` (`SD2024/0087779`) was denied. Because `REY MAPACHE` lacks a figurative logo in Class 32, the brewery can very likely **keep its viking raccoon engraved illustration** and change only the wordmark (still verify Class 43).
- **Finalist shortlist (active partner vote):**
  - **`BANDIR`** *(top recommendation)*: Old Germanic root (*bandwjan* = to outlaw, historical origin of *bandido*). Checked `*BAND*` in Class 32: **clear** (existing marks *El Mono Bandido*, *Bandola*, *Goudenband*, *Sabandija Drinks* are distinct). Strong 2-syllable bar callout, zero spelling ambiguity, fits the viking logo + *"La pola para bandidos"* slogan.
  - **`VASBIER`**: Spanish-friendly phonetic adaptation of German *Waschbär* (raccoon) + *Bier*. Replaced **`BACHBIAR` / `BACHBIER`** (checked `*BACH*` in Class 32: clear, but dropped as hard to pronounce/spell in Colombia). Still needs SIPI check; minor V/B spelling ambiguity.
  - **`BANDI`**: Checked `*BANDI*` in Classes 32 & 43 — clear in Class 32, though `Bandi Doggy's HOT DOGS` (`SD2024/0110614`) is registered in Class 43; softer tone than `BANDIR`.
  - **`VARKO`**: Checked `*VARK*` in Class 32 — **0 results** (cleanest legal slate; from Old Norse *vargr* = outlaw + street nickname `-ko`).
- **Rejected / High-risk candidates:**
  - `RAKKO`: Phonetic conflict risk in Class 32 with `CASARAKÚ` (`SD2026/0097907`, pending examination; `Cervecería Rakú` `SD2023/0105807` was denied) and registered `QRAKA` (`SD2025/0062738`) / `URAKUS` (`SD2019/0057410`).
  - `TANUKI`: Rejected due to Japanese cultural clash with the viking raccoon logo.
  - `LA MADRIGUERA` (active Bogotá brewery *Madriguera Brewing*) and `BERSERKER` (already blocked/saturated in Class 32).

## Open Next Steps

1. Confirm final partner vote between **`BANDIR`** and **`VASBIER`**.
2. Run SIPI checks in **Classes 33 and 43** for the winner (plus **Class 32** for `VASBIER` if selected), and cross-check RUES + Instagram handles.
3. File the SIC mixed-mark application (new name + existing viking raccoon illustration) before printing INVIMA-compliant labels and launching the transition campaign.
