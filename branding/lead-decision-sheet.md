# Project-lead brand decision sheet

**Review status: PENDING. Nothing in this package is approved identity.** Prepared 9 December 2026 for project lead review.

## Recommendation

Review the **Square Datum + Dual-Claim Rekha** family as the lead candidate: `pramrekha-emblem-*` for the standalone emblem, `pramrekha-horizontal-*` for headers, `pramrekha-vertical-*` for stacked placements, `pramrekha-square-tile-*` for app tiles, monochrome variants for print, and `pramrekha-favicon-32.svg` at small sizes. The concept connects a bounded evidence sheet, measured locator ticks, two distinct claim strokes, and a central comparison point. Its gap/interval should read as a reviewable relation, not a certification seal. This is a recommendation to review, not a final selection.

Why this route: it fits the product’s source locator, provenance, paired-claim assessment, and human-review concepts, while the restrained slate/vellum palette fits the proposed dark shell and possible light theme. Keep the initial folio and interval explorations archived as alternatives. Review the anatomy diagram and identity board alongside the SVG family before deciding.

## Naming questions for the lead

1. What is the intended derivation or story behind “PRAMREKHA”? Current files do not establish owner intent.
2. How should the team pronounce it? Suggested English approximation “prahm-ray-kha” is unverified; please provide preferred pronunciation/phonetic spelling.
3. Is `EVIDENCE BEFORE VERDICT` the desired descriptor? Alternatives in the brief remain unapproved.
4. Is roman-script-only identity preferred, or should Indic-script treatment be explored with a fluent reviewer?

## Palette and contrast evidence

All colors are proposed. Palette calculations in `palette/tokens.md` report WCAG 2.2 contrast: Charcoal Ink `#1C1917` on Alabaster Vellum `#FAF7F2` 16.37:1; Deep Brass `#87622A` on Vellum 5.16:1; Blueprint Teal `#2D6A7A` on Vellum 5.69:1; Vermilion `#C24A32` on Vellum 4.55:1; Vellum on Obsidian `#0E1722` 16.88:1; Calibrated Brass `#CFA86A` on Obsidian 8.13:1; Cool Mist `#9AA8B8` on Obsidian 7.44:1; Cyan `#5FB3C8` on Obsidian 7.53:1; Vermilion Light `#E26B52` on Obsidian 5.55:1. Antique Brass `#A37B3E` on Vellum is 3.60:1: suitable for essential non-text graphics, not normal-size text. These are documented calculations, not an audit of rendered UI states; validate focus, borders, hover, disabled, and status combinations in implementation. Status must also have text/icons.

## Explicit approvals requested

- Select, revise, or reject the recommended logo family; confirm permitted lockups and favicon/app-icon use.
- Approve or revise palette and semantic status color intent.
- Confirm name derivation, pronunciation, descriptor, and script approach.
- Approve font direction/licensing and local/offline font strategy.
- Authorize UI integration and any replacement of `assets/icon.svg` only after selection.
- Set trademark/legal search scope. No trademark clearance is claimed.

## UI/master handoff

UI/master should keep all branding marked proposed until lead response; review asset placement and semantic token mapping against actual dark and light screens; validate all contrast and minimum-size claims in rendered states; preserve architecture labels and avoid implying product capabilities. No app code or existing icon was changed for this decision sheet.

**Source files:** `brand-identity-board.html`, `concepts/concept-rationale.md`, `palette/tokens.md`, `guidelines/ui-handoff.md`, `research/reference-register.md`, `logos/`.
