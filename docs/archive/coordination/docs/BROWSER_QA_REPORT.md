# PRAMREKHA Browser QA Report

Date: 2026-12-09. Environment: disposable local app, frontend `http://localhost:5189/`, API `http://127.0.0.1:8019`; protected root database was not used.

## Page and interaction results

| Page | Test performed | Result | Defect | Fix | Verification |
|---|---|---|---|---|---|
| Application shell / Workspace | Selected project and Pump P-101; navigated back to Workspace | PASS | None reproducible | None | Opened at all four target viewports; no document/main horizontal overflow |
| Projects | Opened project list/create form and API-backed project record | PASS | None reproduced in this pass | None | Navigation opened correct page at all four viewports; project record came from API |
| Entities | Opened entity list; selected the existing Pump P-101 entity | PASS | None reproduced in this pass | None | Entity context and identifier displayed from API |
| Sources | Uploaded the labelled synthetic CSV fixture; observed 3 pending candidate claims and source hash | PASS | Encoding artifacts in source/workflow labels | Replaced confirmed corrupted punctuation in frontend source | Live upload returned actual backend response; source ID/hash displayed |
| Claims | Opened via navigation; claim records rendered from API | PASS | None reproduced in this pass | None | Navigation route/state checked at all four viewports |
| Review queue | Confirmed all 3 generated candidate claims | PASS | None reproduced in this pass | None | Review status updated from API and claim cards refreshed |
| Assessments / Workspace comparison | Evaluated same-time 68/92 degC claims, then 68/70 degC with missing time | PASS, results as below | None; policy does not model operating-condition fields | No assessment-rule changes | UI displayed outcome, policy, explanation and reason code |
| CSV provenance | Opened original CSV from claim card | PASS | None reproduced | None | Dialog displayed source ID, SHA-256, row 2 and verified cell references A2?E2 |
| PDF/TXT/XLSX/JSON/DOCX | No new full end-to-end upload/review was executed in this audit; prior local reports describe separate runs | HISTORICAL EVIDENCE ONLY | Full cross-format rerun outstanding | None in this checkpoint | See prior implementation status sections; do not interpret as fresh regression evidence |
| OCR, images, sensor streams, timeline, graph, export | Checked implemented navigation/modules | NOT IMPLEMENTED | These pages/workflows are absent | None | Remain roadmap items, not working features |

## Pump P-101 browser evidence

Synthetic source `bearing-temperature-readings.csv` produced three claims. The browser confirmed them through the existing human-review controls.

- Claim `a12b0172-da3c-4292-b75f-181f28839067`: 68 degC, 2026-12-08T10:00:00Z, CSV row 2.
- Claim `6c8be74a-c1b0-40d7-abf4-3357b9f5eeb3`: 92 degC, 2026-12-08T10:00:00Z, CSV row 3.
- Their assessment showed **Contradicts**, **Comparability Pass**, `VALUE_CONFLICT`; reason text: ?Values differ by 24.00 ?C after conversion; no engineering tolerance is inferred.?
- Claim `95d688a3-1dac-4d5c-83c3-4f171558268d`: 70 degC, row 4, timestamp missing. Compared with the 68 degC claim it showed **Unresolved**, **Comparability Unknown**, `TIME_UNKNOWN`; reason text: ?MVP policy requires identical explicit timestamps; interval reasoning is not enabled.?
- Original CSV dialog showed source ID `df65c89d-6acf-4b6c-871a-31aeebdf3023`, SHA-256 `5fced3024d5507fba2b337d76d2de91896aafe0b39a247d9a7dd5ffbff8c17d6`, and verified row 2 cells A2?E2.

The engine?s current comparability inputs do not include operating conditions. Thus `VALUE_CONFLICT` is the implemented policy result for matching entity/property/unit/time; it does not prove the physical operating conditions were equivalent.

## Responsive, theme, encoding, console and API checks

| Viewport | Pages navigated | Layout check |
|---|---|---|
| 1440?900 | Workspace, Projects, Sources, Entities, Claims, Assessments, Review queue | Document and main-pane width matched available layout width |
| 1366?768 | Same seven pages | No document/main horizontal overflow |
| 768?1024 | Same seven pages | No document/main horizontal overflow |
| 390?844 | Same seven pages | Document width 375 CSS px inside 390 px viewport; primary navigation scrolls horizontally |

Theme was switched to light; browser state and localStorage both reported `light`. A broad pixel-by-pixel contrast/accessibility audit was not performed. During the final browser interactions, the console had no error entries and no failed API/network entries. API reads and writes used the local backend.

Source scan and fixes covered confirmed mojibake/replacement punctuation in frontend source (including separator, ellipsis, offset and missing-page UI text) and a corrupted TXT Unicode test fixture. Regression tests now cover `?`, `?C`, `?`, `?`, punctuation, Unicode round-trip and UUID serialization. The scan excluded generated `dist` and dependency files.

## Automated verification

- Backend: `python -m pytest -q` ? **47 passed**, one existing Starlette/httpx deprecation warning.
- Frontend: `npm.cmd test` ? **9 passed**.
- Frontend production build: `npm.cmd run build` ? **passed**.

## Remaining limits

This was a navigation/responsive smoke pass plus an end-to-end CSV showcase, not a full interaction test of every control, modal and error path on every page. Direct URL routes are not supported by the current in-memory navigation model. Fresh browser regression workflows for all ingestion formats remain outstanding. OCR, image/drawing understanding, sensor ingestion, timeline, knowledge graph and provenance export remain unimplemented. Production authentication/authorization is also not implemented. Continue the roadmap from scanned-PDF OCR after closing the remaining audit coverage gap.

## Resume checkpoint — 2026-12-09

| Page | Test performed | Result | Defect | Fix | Verification |
|---|---|---|---|---|---|
| Workspace / entity context | Reopened the disposable OCR project and Pump P-101 entity; inspected linked confirmed claim and source card | PASS for this path | None found | None | UI `localhost:5190`, disposable API `127.0.0.1:8022`; real API records shown |
| Sources / scanned PDF | Uploaded a generated image-only synthetic PDF through Sources; read extracted page | PASS for this path | OCR pages were missing from the `pages_with_text` summary count | Count `ocr_review_required` pages as pages with readable extracted text | Reloaded source card showed 1 / 1 pages with text; page reader showed `rapidocr 3.10.1`, `ocr_review_required`, text and explicit uncalibrated-score warning |
| Claims / review queue | Created a manually authored claim from the OCR page through the existing claim API and reviewed it in the UI | PASS for this path | None found | None | Pending item was confirmed; refresh showed it as confirmed |
| Source provenance | Opened the claim's original PDF evidence from the entity claim card | PASS for this path | None found | None | Modal showed source ID `adebc9af-ad7d-4766-963c-27ebc6e5b47c`, SHA-256 `1745b2f6c0d7c4040bed22778cc462110e4a9390454e97433b94ba87fe4f0b0d`, page 1, verified text locator and end-exclusive offsets 0–38 |
| OCR text and score labels | Visually inspected OCR page and saved claim in the browser | PASS for this path | None found | None | UI states score is uncalibrated, not a probability; no page-region highlight is claimed |
| Browser diagnostics | Inspected captured console and network entries | PASS for captured interactions | None found | None | No console errors or failed API requests appeared in the captured 5190/8022 browser entries |

### Viewport and interaction coverage

The OCR workflow was at 1280×800. A resumed navigation/layout pass then clicked Workspace, Projects, Sources, Entities, Claims, Assessments and Review Queue and checked each at 1440×900, 1366×768, 768×1024 and 390×844. At each route/size, `documentElement.scrollWidth <= clientWidth`; mobile content measured 375px inside the 390px viewport. Theme was switched to light and refreshed; both the document theme attribute and local-storage value remained `light`. The full set of controls, error/loading/empty states, all ingestion formats, light and dark appearance at every viewport, direct-route behavior, and browser drag-selection of OCR text remain unverified as one comprehensive audit.

### Automated verification after OCR changes

- Backend: `python -m pytest -q` — **49 passed**, one existing Starlette/httpx deprecation warning.
- Frontend: `npm.cmd test` — **9 passed**.
- Production build: `npm.cmd run build` — **passed**.
- Source scan: no suspicious U+00C3, U+00C2, U+00E2 or U+FFFD code points in frontend/backend source and tests. The tests cover Unicode round-trip and TXT offsets including `·`, `°C`, `µ`, punctuation and UUID display data.

### Roadmap status

Scanned-PDF OCR is now implemented and browser-verified on synthetic disposable data. Image/drawing evidence, sensor time-series, evidence timeline, persisted knowledge-graph navigation and provenance-preserving export remain unimplemented. This QA checkpoint does not mark the complete website audit or full roadmap complete.

## Fresh QA attempt — 2026-12-09

**Result: blocked before browser navigation.** Computer-use inventory returned: “Browsers: Error: The browser access host is unavailable.” No UI/API browser steps were executed, and no fresh E2E is claimed. Historical browser workflows above remain historical only. Automated checks in the current remediation run were backend 51 passed, frontend 9 passed, and production build passed. Fresh browser testing should resume when browser access is available, using a disposable SQLite DB and dedicated source directory per workflow; never use root `pramrekha.db`.


## Restart checkpoint ? 2026-12-09

The T3 restart cancelled the disposable QA servers. The preview browser reports `available=false` with no tab, so the requested interactive browser audit could not resume in this session. No fresh browser verification is claimed. Current checkout scan found no suspicious U+00C3/U+00C2/U+00E2/U+FFFD markers or invalid UTF-8 in source code under `apps`, `backend`, and `tests`. Last executed regression results remain backend 49 passed, frontend 9 passed, production build passed; no code changed since those runs, documentation only.

Next action: when preview browser becomes available, start a disposable app on loopback, verify health, then continue actual major controls and ingestion journeys. Image/drawing implementation remains gated on completing this QA and remains unimplemented. Sensor ingestion, timeline, knowledge graph, and provenance export also remain unimplemented. Protected root database was not accessed.
