# UI token and component handoff

**Status:** Proposed design inputs for UI/main-thread integration; not yet applied to `apps/web` or `assets/icon.svg`.
**Coordinating main thread:** `8bc05365-ef6f-4104-8004-123d7fd96f74` (`PROJECT_2_FINAL_RESEARCH.md unified_multimodal_evi...`)
**Integration status source:** [`../../docs/architecture/INTEGRATION_STATUS.md`](../../docs/architecture/INTEGRATION_STATUS.md)

## Current `apps/web` state vs. proposed brand system

Observed in [`../../apps/web/src/styles.css`](../../apps/web/src/styles.css) (left unmodified by branding):
- **Current dark mode:** `#0a0d14` background, `#111722` panels, `#7158df` / `#8c75ff` violet accents, `#54c99b` green, `#e5b15c` amber.
- **Current light mode (`html[data-theme="light"]`):** `#f5f7f8` background, `#0d302b` forest sidebar, `#0e4439` forest primary button.
- **Current sidebar brand mark:** `.brand-mark` uses a text `"P"` inside a rounded border (`#594bc0` dark / `#10443a` light).

**Proposed integration path (for main thread once lead approves):**
1. **Replace `.brand-mark` and `assets/icon.svg`:** Swap the placeholder `"P"` box for `branding/logos/pramrekha-emblem-dark.svg` (or `pramrekha-favicon-32.svg` at `<= 32px` collapsed rail width, `pramrekha-square-tile-dark.svg` for app tiles, and `pramrekha-horizontal-dark.svg` / `pramrekha-horizontal-light.svg` for headers/banners).
2. **Adopt brand tokens in `:root` and `html[data-theme="light"]`:**
   - Replace ad-hoc violet (`#7158df` / `#8c75ff`) and forest (`#0d302b`) accents with PRAMREKHA's **Prussian Slate (`#142538`) / Obsidian Drafting (`#0E1722`)**, **Calibrated Brass (`#CFA86A` dark / `#A37B3E` graphic light / `#87622A` text light)**, **Alabaster Vellum (`#FAF7F2`)**, **Blueprint Teal/Cyan (`#2D6A7A` / `#5FB3C8`)**, and **Vermilion Gate (`#C24A32` / `#E26B52`)** from [`../palette/tokens.md`](../palette/tokens.md).
   - Keep explicit semantic status labels + icons alongside color (`VALUE_CONFLICT`, `VALUE_COMPATIBLE`, `UNRESOLVED`, `TIME_UNKNOWN`, `REVIEW_REQUIRED`).
3. **Typography & offline bundling:** Pair `IBM Plex Serif` (wordmark/editorial headings, `Georgia` fallback) with `Inter` (UI/body, `Segoe UI` fallback) and `IBM Plex Mono` (`Consolas` / `ui-monospace` fallback for `CLAIM_ID`, `sha256`, locators, and reason codes) using local SIL OFL 1.1 assets or system fallbacks so local-first builds need zero external CDNs.

## Recommended asset mapping (`branding/logos/`)

| UI / Product Slot | Recommended Asset | Notes |
|---|---|---|
| Browser favicon / `<= 32px` collapsed sidebar | `branding/logos/pramrekha-favicon-32.svg` | Simplified 4-tick micro-mark; avoids stroke collapse at 16px–32px |
| App icon / `assets/icon.svg` replacement | `branding/logos/pramrekha-square-tile-dark.svg` | Rounded square Prussian Slate tile with Alabaster + Brass emblem |
| Expanded sidebar / header (`>= 36px` icon) | `branding/logos/pramrekha-emblem-dark.svg` (or `-light.svg`) | Full 10-tick Square Datum emblem |
| Wide header / docs / welcome banner | `branding/logos/pramrekha-horizontal-dark.svg` / `-light.svg` | Emblem + brass divider + `Pramrekha` serif wordmark + `EVIDENCE BEFORE VERDICT` |
| Auth / empty-case / PDF cover | `branding/logos/pramrekha-vertical-dark.svg` / `-light.svg` | Stacked vertical lockup |
| Print / single-ink stamps | `branding/logos/pramrekha-emblem-mono-dark.svg` / `-light.svg` | 1-color Charcoal Ink / Alabaster |

## Decision log

| Date | Decision | State |
|---|---|---|
| 2026-12-08 | Initial exploratory concepts (`concept-a-folio.svg`, `concept-b-interval.svg`); keep `assets/icon.svg` unchanged. | Superseded / Archived |
| 2026-12-08 | Analyzed owner's sibling project (**Pramnay**) visual architecture and adapted design DNA to PRAMREKHA as an **Orthographic Square Datum + Dual-Claim Rekha** system (`pramrekha-emblem-*`, `square-tile-*`, `horizontal-*`, `vertical-*`, `favicon-32`, `anatomy-diagram`). | Proposed |
| 2026-12-08 | Defined Prussian Slate / Obsidian Drafting + Antique Brass + Alabaster Vellum + Blueprint Teal + Vermilion Gate palette with verified WCAG 2.2 contrast checks. | Proposed |
| 2026-12-08 | Audited `apps/web/src/styles.css` and `INTEGRATION_STATUS.md` (no edits made); documented exact token/mark migration handoff for main thread `8bc05365-ef6f-4104-8004-123d7fd96f74`. | Handoff ready |
| 2026-12-08 | Documented Sanskrit *pramāṇa* + *rekhā* lexical findings while keeping owner naming intent & pronunciation tagged as `INFERRED / UNVERIFIED` pending owner confirmation. | Research constraint |
| 2026-12-08 | No final mark, trademark clearance, or external publication authorized by this work. | Boundary |
