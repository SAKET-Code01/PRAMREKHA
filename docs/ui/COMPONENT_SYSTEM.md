# Component System

**Status:** current component boundaries for `apps/web`, updated 8 Dec 2026.

## Shared pieces

- `App` composes the application shell and current route/view state. Split further only when repeated route logic appears.
- `SectionTitle` provides consistent eyebrow/title hierarchy.
- `RecordsTable` renders API-backed project, entity, claim and assessment rows; empty state is passed by the consumer.
- `SourceList` renders source DTO metadata, origin, processing state, hash, PDF text availability, and only API-authorized actions.
- `ClaimCard` renders raw claim value, review status, source/locator and original time text.
- `PdfPreview` reads page metadata and page text from API; it shows extraction status, 1-based page locator and extractor/version. It does not render a fake PDF page or claim.
- `Empty` is used for real empty/unavailable data states.
- Shared theme variables in `styles.css` define page/sidebar/surface, text, border, action, success, warning, and danger colors for both themes; components consume these tokens instead of parallel theme-specific override sets.

## Component rules

Keep tables semantic; keep buttons keyboard-operable; show status words as well as color. Source content actions require `content_available`; page preview appears only for PDF source records. Review actions exist only for pending claims and call the API. Assessment results are displayed only after a response or when returned in the assessment list. Confidence remains unavailable/uncalibrated rather than rendered as a number.

Avoid component-specific palette literals when a semantic theme token can be used. The theme toggle describes its action (sun + “Light mode” while dark; moon + “Dark mode” while light) and persists the selected theme in local storage when available.

## Not implemented as UI components

No graph, timeline, confidence meter, OCR/image viewer, audit feed, synthetic dashboard cards, or generic document viewer is present. Add these only after corresponding real API data and behavior exist.
