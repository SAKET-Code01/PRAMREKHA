# Palette and semantic tokens — proposed

All values are **PROPOSED**, not approved production UI tokens. Contrast ratios below were computed directly from sRGB relative luminance using the WCAG 2.2 formula; re-verify against final rendered component states (hover, disabled, focus, borders) in `apps/web`.

- **WCAG 2.2 SC 1.4.3 targets:** `>= 4.5:1` for normal text, `>= 3.0:1` for large text (`>= 18pt` or `14pt` bold).
- **WCAG 2.2 SC 1.4.11 target:** `>= 3.0:1` for UI component boundaries and essential graphical objects.
- **Semantic rule:** Never convey conflict, compatibility, or unknown status by hue alone.

## Brand & Surface Palette

| Token | Hex | Psychology / Role | Surface Pairing & Notes |
|---|---|---|---|
| `brand.slate` | `#142538` | **Prussian Slate** — Primary architectural & engineering anchor | Dark lockup fill, light-mode primary emblem ink, primary headers |
| `brand.brass` | `#A37B3E` | **Antique Brass** — Precision instruments & comparability fulcrum | Light-mode non-text emblem/divider accent (`3.60:1` on Vellum, passes SC 1.4.11) |
| `brand.brassText` | `#87622A` | **Deep Brass** — Text-safe brass for light backgrounds | Small brass labels/subtitles on `#FAF7F2` (`5.16:1`, passes SC 1.4.3) |
| `brand.brassLight` | `#CFA86A` | **Calibrated Brass** — High-contrast brass for dark backgrounds | Dark-mode emblem accent, dividers, tracked subtitles (`7.00:1` on `#142538`, `8.13:1` on `#0E1722`) |
| `surface.vellum` | `#FAF7F2` | **Alabaster Vellum** — Paper clarity & calm light canvas | Light theme canvas, dark-mode primary emblem ink |
| `surface.cardLight` | `#FFFFFF` | **Pure Sheet** — Raised light evidence cards | Light-mode cards over `#FAF7F2` with `#E2DDD2` hairline border |
| `surface.obsidian` | `#0E1722` | **Obsidian Drafting** — Restrained dark workspace shell | Primary dark shell background aligning with `docs/ui/UI_THREAD_HANDOFF.md` |
| `surface.darkRaised` | `#142538` | **Prussian Slate** — Raised dark evidence/assessment cards | Cards/panels over `#0E1722` with subtle `#263D57` border |
| `text.ink` | `#1C1917` | **Charcoal Ink** — High-contrast editorial type | Light-theme primary body and serif wordmark |
| `text.darkPrimary` | `#FAF7F2` | **Alabaster Vellum** — Dark-theme primary text | Dark-theme body and serif wordmark |
| `text.darkMuted` | `#9AA8B8` | **Cool Mist** — Dark-theme secondary metadata/labels | Locators, timestamps, secondary field labels |
| `brand.traceLight` | `#2D6A7A` | **Blueprint Teal** — Provenance trace & locator link (light) | Source links and trace highlights on `#FAF7F2` |
| `brand.traceDark` | `#5FB3C8` | **Blueprint Cyan** — Provenance trace & locator link (dark) | Source links and trace highlights on `#0E1722` |
| `status.conflictLight` | `#C24A32` | **Vermilion Gate** — Critical hold / `VALUE_CONFLICT` (light) | Paired with explicit reason code & icon |
| `status.conflictDark` | `#E26B52` | **Vermilion Light** — Critical hold / `VALUE_CONFLICT` (dark) | Paired with explicit reason code & icon |
| `status.unknownLight` | `#4A5562` | **Muted Slate** — `UNRESOLVED` / `UNKNOWN` neutral label (light) | Abstention badges and missing-prerequisite indicators |

## Verified WCAG 2.2 Contrast Ratios

| Foreground | Background | Ratio | Compliance |
|---|---|---|---|
| `#142538` (Prussian Slate) | `#FAF7F2` (Alabaster Vellum) | **14.54:1** | AAA normal & large text |
| `#1C1917` (Charcoal Ink) | `#FAF7F2` (Alabaster Vellum) | **16.37:1** | AAA normal & large text |
| `#87622A` (Deep Brass) | `#FAF7F2` (Alabaster Vellum) | **5.16:1** | AA normal text |
| `#A37B3E` (Antique Brass) | `#FAF7F2` (Alabaster Vellum) | **3.60:1** | AA non-text (SC 1.4.11) & large bold text only; use `#87622A` for small text |
| `#2D6A7A` (Blueprint Teal) | `#FAF7F2` (Alabaster Vellum) | **5.69:1** | AA normal text |
| `#C24A32` (Vermilion Gate) | `#FAF7F2` (Alabaster Vellum) | **4.55:1** | AA normal text |
| `#FAF7F2` (Alabaster Vellum) | `#0E1722` (Obsidian Drafting) | **16.88:1** | AAA normal & large text |
| `#FAF7F2` (Alabaster Vellum) | `#142538` (Prussian Slate) | **14.54:1** | AAA normal & large text |
| `#CFA86A` (Calibrated Brass) | `#0E1722` (Obsidian Drafting) | **8.13:1** | AAA normal & large text |
| `#CFA86A` (Calibrated Brass) | `#142538` (Prussian Slate) | **7.00:1** | AA/AAA normal text |
| `#9AA8B8` (Cool Mist) | `#0E1722` (Obsidian Drafting) | **7.44:1** | AAA normal text |
| `#5FB3C8` (Blueprint Cyan) | `#0E1722` (Obsidian Drafting) | **7.53:1** | AAA normal text |
| `#E26B52` (Vermilion Light) | `#0E1722` (Obsidian Drafting) | **5.55:1** | AA normal text |
