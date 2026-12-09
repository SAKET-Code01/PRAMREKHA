# Concepts, Anatomy, and Lockup Construction

**Status:** All marks in `branding/logos/` are **PROPOSED EXPLORATIONS**. Do not replace `assets/icon.svg` or use as a final identity without project lead approval and legal clearance.

## 1. Emblem Anatomy & Purpose Encoding (`pramrekha-anatomy-diagram.svg`)

Every stroke and gap in the PRAMREKHA emblem encodes a specific architectural guarantee from `PRAMREKHA_MVP_ARCHITECTURE.md`:

| # | Component | Visual Geometry | Engineering & Domain Meaning |
|---|---|---|---|
| **1** | **Datum Containment Frame** | Outer chamfered-square boundary (`88×88` within `128×128` grid) with 10 outward vernier/metrology datum ticks on cardinal and quarter axes | Echoes ISO 128 / ASME Y14.5 datum reference frames and born-digital bounding-box locators. Establishes a bounded, inspectable case scope rather than an unbounded black box. |
| **2** | **Provenance Spine & Folio (`P`)** | Left vertical stem (`x=43`) ascending to a 45° chamfered top-right document fold | Forms the `P` of *Pramrekha* while visually referencing a physical/digital specification sheet. Anchors every extracted claim to immutable source bytes (`sha256`) and page/row locators. |
| **3** | **Dual-Claim Evidence Ledger (`Rekha`)** | Two stepped horizontal bars (`y=74` in Primary Slate/Vellum; `y=86` in Antique Brass) beneath the `P` crossbar | Encodes *Rekhā* (line/trace) and PRAMREKHA's non-averaging rule: raw lexical evidence (`Claim A / raw`) and normalized lineage (`Claim B / derived`) are preserved side by side without erasing disagreement. |
| **4** | **The Honest Gap** | Deliberate open portal in the upper-right quadrant (`~1:30` corner break between `x=80,y=20` and `x=108,y=48`) | Encodes first-class abstention: when identity, time, unit, scope, or coverage is missing, PRAMREKHA outputs `UNRESOLVED` or `REVIEW_REQUIRED` instead of forcing closure. |
| **5** | **Witness Terminal Stops** | Perpendicular T-bars terminating both ends of the inner brass rail (`x=74,y=29` and `x=99,y=54`) | Modeled on ASME Y14.2 extension/witness line stops. Holds the verification boundary explicitly open until deterministic gate checks pass. |
| **6** | **Comparability Gate Fulcrum** | Rotated square (hollow brass diamond) with an `evenodd` aperture centered at `(79, 60)` where the `P` crossbar meets the gate axis | Represents the deterministic Comparability Gate (`PASS / FAIL / UNKNOWN / CONDITIONAL` across 6 dimensions). The hollow center signifies transparency—inspectable rule traces rather than an opaque score. |
| **7** | **Brass Verification Rail** | Fine inner concentric chamfered bracket (`2.2px` Antique Brass) inset `9px` inside the datum frame | Separates raw ingested source records from deterministic gate evaluation and human `ReviewEvent` sign-off. |

*(Historical note: Early pre-reference sketches `concept-a-folio.svg` and `concept-b-interval.svg` remain archived in `branding/logos/` for decision-log traceability and are superseded by this Square Orthographic Datum series.)*

## 2. Logo Shape & Lockup System (`branding/logos/`)

All variants are pure, dependency-free SVG with `evenodd` apertures so transparent backgrounds render cleanly on any surface:

| Pattern | File(s) | Aspect / Grid | Intended Context |
|---|---|---|---|
| **Square Emblem (Color)** | `pramrekha-emblem-light.svg`, `pramrekha-emblem-dark.svg` | `1:1` (`128×128`) | Standalone mark on light/vellum or dark/slate surfaces; clear space >= `16px` (`12.5%` of width) on all sides |
| **Square Emblem (Mono)** | `pramrekha-emblem-mono-dark.svg`, `pramrekha-emblem-mono-light.svg` | `1:1` (`128×128`) | Single-ink print, technical stamps, documentation headers, laser/engraved labels |
| **Square App Tile** | `pramrekha-square-tile-dark.svg`, `pramrekha-square-tile-light.svg` | `1:1` (`128×128`, `rx=24`) | Desktop/web app icon tiles, launcher shortcuts, profile avatars |
| **Micro Favicon** | `pramrekha-favicon-32.svg` | `1:1` (`32×32`, `rx=7`) | Browser tabs and `16px–32px` UI badges; simplified to 4 cardinal ticks, heavier `2.1px` strokes, and solid brass diamond to prevent stroke collapse |
| **Horizontal Lockup** | `pramrekha-horizontal-light.svg`, `pramrekha-horizontal-dark.svg` | `4:1` (`640×160`) | Top navigation headers, README/documentation banners, slide title bars (`Emblem | Wordmark + Descriptor`) |
| **Vertical / Stacked Lockup** | `pramrekha-vertical-light.svg`, `pramrekha-vertical-dark.svg` | `8:8.5` (`320×340`) | Login/workspace welcome cards, PDF report covers, square/portrait collateral |
| **Annotated Anatomy** | `pramrekha-anatomy-diagram.svg` | `16:9` (`960×540`) | Brand specification sheets, onboarding docs, design reviews |

## 3. Scalability & Minimum Size Rules

- **Full 10-tick emblem (`pramrekha-emblem-*`):** Validated visually down to **`36px`**. Never render the full 10-tick mark below `32px`.
- **Micro Favicon (`pramrekha-favicon-32.svg`):** Required for **`16px–32px`** slots (browser favicon, compact sidebar collapsed trigger).
- **Clear space:** Maintain at least `12.5%` of emblem width (16 units in the `128×128` grid) around the outer tick tips; do not add drop shadows, neon glows, bevels, or gradients.

## 4. Typography System (PROPOSED)

| Role | Primary Face | Offline / System Fallback | Use |
|---|---|---|---|
| **Display & Wordmark** | `IBM Plex Serif` (600/700, SIL OFL 1.1) | `Georgia, 'Times New Roman', serif` | Product wordmark (`Pramrekha`), report headers, architectural titles |
| **UI & Body** | `Inter` (400/500/600/700, SIL OFL 1.1) | `'Segoe UI', system-ui, sans-serif` | Application navigation, claim explanations, gate reason prose, tracked uppercase descriptors |
| **Telemetry & Audit IDs** | `IBM Plex Mono` (400/500, SIL OFL 1.1) | `Consolas, ui-monospace, monospace` | `CLAIM_ID`, `SHA-256` digests, `PAGE_BBOX` locators, `Pint` unit tags, `UNRESOLVED` reason codes (`tabular-nums`) |

**Offline/local-first rule:** Bundle chosen SIL OFL fonts locally in `apps/web` or rely on system fallbacks rather than making runtime requests to external CDNs in local-first deployments. Do not apply faux-Indic decorative display fonts to `PRAMREKHA`.

## 5. Iconography & Diagram Notation (PROPOSED)

- Use one consistent `1.75px–2px` outline stroke icon set (e.g., Lucide) paired with explicit text labels.
- **Provenance traces:** Solid trace lines denote verified parent-child lineage; dashed lines may denote proposed/candidate links *only* when an explicit legend defines them.
- **Abstention & status badges:** Never communicate `CONTRADICTION`, `COMPATIBLE`, `UNRESOLVED`, or `REVIEW_REQUIRED` by color alone; pair color with explicit reason-code text and distinct icons (e.g., diamond-gap/question for `UNRESOLVED`, opposing bars for `VALUE_CONFLICT`, double-check/equals only for verified `VALUE_COMPATIBLE` with rule version).
