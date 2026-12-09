# PDF ingestion research and decision

---

## Independent verification addendum — 9 December 2026

This appendix updates the document-processing comparison without rewriting the earlier implementation rationale. The source inspection confirms the current pypdf vertical slice is useful for born-digital page text, but its present page-only locator is not equivalent to exact passage/region provenance. No new extraction library was installed and no comparative benchmark was run.

### Findings and status

| Status | Finding | Decision impact |
|---|---|---|
| **VERIFIED FACT** | The current pypdf stable text-extraction docs show ordinary text extraction and a layout mode, explicitly say image-only pages need OCR, expose visitor callbacks with transformation matrices, and warn that parsing an uncompressed stream can consume very large memory (the docs cite a 300 MB stream requiring 10 GB RAM). Complex-document coordinate calculations may be difficult. | Existing 10 MiB/page/character limits are useful for normal bounded work but do not prove safety against hostile compressed content streams. Keep parsing off the event loop, add an isolated process/CPU-memory-time boundary before untrusted production uploads, and preserve explicit failure states. Do not claim exact text geometry from the current pypdf page artifact. |
| **VERIFIED FACT** | Official PyPI lists Docling **2.157.0 uploaded 8 December 2026**; the older 2.31.0 pin/citation in the original research master is stale as a “current” version. | Treat the prior version reference as historical. Do not upgrade or add Docling until fixture compatibility, dependency/model sizes, runtime/license inventory, and system requirements are measured. A small Python wheel size does not describe its transitive runtime/model footprint. |
| **VERIFIED FACT** | Current OCRmyPDF docs describe separate platform installation paths; Linux packages can bring Tesseract/Ghostscript and native dependencies, while platform distributions may lag the latest package. | Local OCR avoids sending documents to an API but adds native packaging, language-data, CPU, output-size, and OCR-quality maintenance. Keep it as a candidate pending representative scan fixtures. |
| **VERIFIED FACT** | PyMuPDF `TextPage` docs describe structured page text/images; its page methods provide word/block/geometry APIs. Official licensing remains AGPLv3 or commercial. | It is a plausible geometry candidate if clickable region provenance becomes a must-have, but licensing and coordinate transforms need a deliberate review. No accuracy/performance result is claimed. |
| **VERIFIED FACT** | Microsoft Document Intelligence Layout docs describe pages, text, paragraphs, tables, figures, polygons/bounding regions, and spans into full content. | This is a useful managed reference implementation for layout and geometry. Price is **UNKNOWN** in this review; consult the regional calculator for region/model/page-volume assumptions. Data upload, regional handling, provider outage, and procurement must be evaluated before any use. |
| **RESEARCH-BASED RECOMMENDATION** | Keep pypdf as a narrow, low-dependency baseline while the product only needs bounded born-digital page text. Gate the next adapter choice on the missing capability: PyMuPDF/Docling for geometry and layout; OCRmyPDF/Tesseract for scanned pages; a cloud service only if data handling and operating cost are acceptable. | Avoid replacing a stable baseline with an unbenchmarked framework. Compare open and managed candidates on the same owned corpus. |
| **OPEN RESEARCH QUESTION** | A locator can be a quote/character range, a rendered-page polygon, or both. The current API returns a 1-based page locator and extracted page text only. | Define the source viewer coordinate convention and artifact versioning before claiming exact region traceability or authoring PDF-derived claims. |

### Benchmark design before adoption

Build an owned/licensed corpus with born-digital prose, multi-column/rotated pages, vector tables, scanned tables, image-only and mixed pages, engineering symbols, malformed files, and adversarially large/deeply compressed streams. Annotate expected text, table cells, page/region polygons, and source hashes. Compare candidates on text/table quality and locator correctness, abstention/failure rate, cold start, peak RSS, CPU time, throughput, install/model size, offline operation, licenses, and human correction effort. For a hosted provider, add regional costs, upload/retention/data-residency terms and network/outage behavior. Run reproducibly before selecting a next-stage adapter; **no results are available yet**.

### References reviewed 9 December 2026

| Source | What it verifies | Limit |
|---|---|---|
| [pypdf, Extract Text from a PDF](https://pypdf.readthedocs.io/en/stable/user/extract-text.html), current stable documentation | Extraction modes, OCR distinction, content-stream memory warning, visitor coordinate caveat | Does not establish PRAMREKHA workload performance or adversarial safety |
| [Docling PyPI release history](https://pypi.org/project/docling/), docling-project | 2.157.0 release uploaded 2026-12-08 | Does not establish package compatibility, runtime/model footprint, or model licenses for our deployment |
| [OCRmyPDF installation guide](https://ocrmypdf.readthedocs.io/en/stable/installation.html), OCRmyPDF contributors | Platform-specific installation and native dependency/package-version concerns | Does not establish engineering-document OCR accuracy |
| [PyMuPDF TextPage reference](https://pymupdf.readthedocs.io/en/latest/classes/textpage.html), Artifex | TextPage structured extraction API | Does not benchmark exact locator replay on our PDFs |
| [PyMuPDF licensing](https://pymupdf.io/licensing), Artifex | AGPLv3 or commercial licensing path | Re-check exact release and distribution model before adoption |
| [Azure Document Intelligence Layout](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept/layout), Microsoft | Layout response structures, page geometry, paragraphs, tables and figures | Regional price and contractual data-handling details remain unverified here |

**Research trace:** New sources were checked after the original implementation decision. The implementation remains pypdf-only. This addendum changes the risk assessment and benchmark gate, not the current API behavior. UI and threat boundaries are tracked in `docs/architecture/INTEGRATION_STATUS.md` and `docs/architecture/SECURITY_REVIEW.md`.

**Reviewed:** 8 December 2026  
**Status:** baseline implemented; layout, OCR, and adversarial-input suitability remain open.  
**Decision owner:** architecture/backend.  
**Access date for all linked sources:** 8 December 2026.

## Decision summary

Use pypdf for the first PDF capability: retain the original bytes and SHA-256, extract page text from born-digital PDFs, persist one versioned `SourcePageArtifact` per page, and expose a 1-based `pdf_page` locator. Extracted text is a derived artifact, not a ClaimRecord. No automatic claim inference, table reconstruction, OCR, model call, or confidence score is enabled. Pages with no text remain `no_text`, and the source is marked `partial` with a warning. This enables source retrieval and review planning without presenting missing OCR as absence of evidence.

Upload boundary in the current local implementation: 10 MiB, 100 pages, 100,000 extracted characters per page, 1,000,000 characters per document. Encrypted, invalid, empty, and over-page-limit PDFs receive stable errors. Extraction runs in a worker thread to avoid synchronously blocking the API event loop. These limits and library defenses are not a complete hostile-file sandbox; internet-facing production ingestion must use isolated workers with CPU/memory/time limits, malware policy, and retention controls.

## Alternatives compared

| Option | Appropriate use | Strengths | Limits, cost, license | Decision |
|---|---|---|---|---|
| pypdf 7.3.1 | Native text/metadata from digital PDFs | Pure Python, no model/GPU download, BSD-3-Clause; simple deployment; page-level iteration | Does not OCR; PDF is a visual format without guaranteed semantic reading order or table structure; output must be human checked | **Use now** for bounded page text, after upgrading runtime to 7.3.1 and rerunning tests |
| PyMuPDF | Fast text extraction with word/block/page geometry; OCR integration through Tesseract | Geometry can support future source-region review; feature-rich | AGPLv3 or commercial license; OCR requires separate Tesseract; more capability than this phase needs | Defer unless geometry/performance benchmark and license review justify it |
| Docling | Layout-aware documents, tables, OCR and broader formats | Unified document representation; configurable pipeline; PDF, Office, images and more | MIT core license, but model/runtime dependencies, downloads, memory, setup and maintenance need inventory; more expensive operational surface than simple text extraction | Evaluate on a representative, licensed fixture set before adoption |
| OCRmyPDF + Tesseract | Searchable OCR layer for scanned PDFs | Local/open-source pipeline, batch processing, can preserve an original PDF while adding text layer; no per-page API fee | CPU-intensive; needs rasterizer and OCR language data; OCR errors and region alignment need explicit review; packaging/platform complexity | Candidate for next phase only, triggered by scans and validated against labeled pages |
| Managed OCR/document APIs | Higher-volume managed extraction where operations are more valuable than local control | Avoids local model operations; may expose layout/table features | Usage, network, data residency, retention, privacy and provider outage costs; current volume/provider/region not defined | Do not select without a procurement and privacy case |

## Evidence and implementation implications

1. pypdf's current documentation describes text extraction and explicitly distinguishes it from OCR. It explains that PDF lacks a semantic layer, so order, headers/footers, and tables are ambiguous. Its extraction guide warns that content stream parsing may consume substantial memory and visitor coordinates may be wrong for complex PDFs. Therefore the API stores full page text only, does not promise character geometry, and never creates a claim from it.
2. The project's local baseline is Python 3.10.11. The official pypdf release page lists 7.3.1 dated 8 Dec 2026. Runtime compatibility is checked by running the same tests under the required version; requirements use a bounded major range rather than a moving `latest` dependency.
3. pypdf documents reading limits and notes that consumers must catch exceptions that could crash a service. Application byte/page/text caps help bound ordinary cases but do not make parsing safe for arbitrary public uploads. Production needs a queue worker/process boundary with resource limits and observable timeout/failure status.
4. Docling's official format matrix includes PDF, office formats, CSV and common images; its architecture uses a conversion pipeline and document representation. This offers a future layout/table path, but no evidence yet shows that it is more accurate for PRAMREKHA's engineering forms. Use a fixture benchmark; do not switch based on format coverage alone.
5. OCRmyPDF documents using Tesseract and a PDF rasterizer to produce a searchable OCR layer. This fits offline operation and avoids per-call API fees, with CPU/runtime and quality-validation costs instead. The OCR output would remain a derived artifact requiring reviewer confirmation and page/region-level provenance.
6. PyMuPDF's official license page states AGPLv3 or commercial licensing. pypdf's repository license is BSD-3-Clause; Docling's repository license is MIT. Transitive model, rasterizer, font, and OCR assets need separate license review before distribution.

## Quality gate before layout/OCR selection

Assemble licensed/owned fixtures containing digital maintenance prose, multi-column text, rotated text, vector tables, scanned tables, image-only pages, mixed text/image, malformed PDFs, and common engineering symbols. Record source bytes/hash, expected page text, table cells, locator target, language, render resolution, and manual labels. Compare pypdf, Docling and (if approved) PyMuPDF/OCRmyPDF on:

- text character/word error rate for OCR pages;
- table cell precision/recall and merged-cell cases;
- page/region locator correctness when the UI opens the original;
- extraction failure and abstention rates;
- cold-start size, peak RSS, CPU time, and throughput on the supported laptop/server tier;
- dependency and model download size, offline installation, licenses, and update burden.

No accuracy or performance result is claimed until this fixture set exists and the evaluation is run reproducibly. OCR confidence is not a calibrated PRAMREKHA conflict confidence.

## Operational behavior and next phases

1. **Current:** API upload, original content retrieval, page artifact list/read, extraction version, no-text/truncated/failed state, no claims from PDF text.
2. **MVP next:** UI upload and page text/source viewer; human claim authoring against a page locator; integration checks proving the viewer's page number opens the same source page. Add database migrations before evolving the artifact schema.
3. **Next stage:** evaluate OCRmyPDF/Tesseract versus a Docling OCR pipeline on the fixture set, preferably in an isolated worker. Route image-only pages to `needs_ocr`; preserve OCR engine/model version and page regions; human confirms any claim candidates. If OCR is missing/fails, page status remains visible and deterministic comparison remains unchanged.
4. **Future:** layout/table extraction or image/drawing understanding only when representative examples and target workflows justify complexity. LLM/VLM can suggest structured candidates behind an adapter, never decide comparability or resolve disagreements.

## References

| Source / organisation | Publication or version date | What it supports | Decision affected |
|---|---|---|---|
| [pypdf documentation, Extract Text from a PDF](https://pypdf.readthedocs.io/en/stable/user/extract-text.html), py-pdf | Current stable docs; access 2026-12-08 | Text extraction API, lack of semantic layout, scanned-page limitations, complexity and coordinate caveats | Keep output at page-level text; no claim inference or exact text-region claim |
| [pypdf documentation, Security](https://pypdf.readthedocs.io/en/stable/user/security.html), py-pdf | pypdf 7.3.1 docs; access 2026-12-08 | Parser limits, exception handling responsibility | Add bounded uploads and explicit failure states; isolate before production |
| [pypdf releases](https://github.com/py-pdf/pypdf/releases), py-pdf | v7.3.1 released 2026-12-08 | Current release at research date | Version baseline and dependency compatibility check |
| [pypdf license](https://github.com/py-pdf/pypdf/blob/main/LICENSE), py-pdf | Repository license; access 2026-12-08 | BSD-3-Clause terms | Low-friction open-source choice; preserve notices on redistribution |
| [Docling supported formats](https://docling-project.github.io/docling/usage/supported_formats/), IBM Research and contributors | Current docs; access 2026-12-08 | PDF/layout pipeline's broad format scope | Evaluate when richer layout/table/OCR capability is needed |
| [Docling architecture](https://docling-project.github.io/docling/concepts/architecture/), IBM Research and contributors | Current docs; access 2026-12-08 | Conversion pipeline and unified document representation | Treat as heavier adapter candidate rather than a simple text parser |
| [Docling license](https://github.com/docling-project/docling/blob/main/LICENSE), docling-project | Repository license; access 2026-12-08 | MIT license for core repository | Core permissive, but review model and transitive dependencies separately |
| [OCRmyPDF introduction](https://ocrmypdf.readthedocs.io/en/latest/introduction.html), OCRmyPDF contributors | v17.15.1 docs; access 2026-12-08 | OCRmyPDF uses Tesseract and rasterization to add searchable text layer | Offline OCR candidate; plan CPU, native tools and OCR validation |
| [PyMuPDF licensing](https://pymupdf.io/licensing), Artifex | Current licensing page; access 2026-12-08 | AGPLv3 or commercial license path | Keep out of baseline absent license/performance need |

## Implementation update — local scanned-page OCR (9 December 2026)

### Decision and evidence

The first scanned-page adapter is implemented as an optional local path: pypdf remains the born-digital extractor; PDFium rendering (`pypdfium2`) and RapidOCR handle pages with no digital text. OCR artifacts retain a distinct extraction method/version and page locator. Their page status is `ocr_review_required`; no OCR claim is created automatically. A claim can only be authored through the existing human workflow and remains Pending Review. The UI shows the OCR text and a mean raw line score, labels the score uncalibrated, and states that text selection is anchored to extracted text rather than a visual highlight on the original page.

This is a feasibility choice, not a comparative benchmark result. A synthetic image-only PDF smoke test recognized its printed text and the disposable browser flow verified upload, page display, review-required labeling, claim review and source/hash/page/offset provenance. It does not establish engineering drawing or table accuracy. The UI and API do not promise calibrated OCR confidence, original-page region matching, line-level evidence geometry, or robust behavior under hostile PDF parsing. Optional dependencies are isolated in `requirements-ocr.txt`; installations without them expose OCR as unavailable rather than silently treating an image-only PDF as empty digital text.

### Current classification

- **VERIFIED FACT:** Current RapidOCR release metadata reports version 3.10.1 and Apache-2.0; its documented result includes text boxes/text and engine scores. pypdfium2 5.15.2 documents PDFium bindings and its package metadata lists BSD-3-Clause/Apache-2.0 licensing; its PDFium dependency/license notices must be included in redistribution review. ONNX Runtime 1.22.1 package metadata reports MIT licensing.
- **ENGINEERING ASSUMPTION:** A CPU-local RapidOCR path is an acceptable first offline adapter for readable scanned text in this local demo. The current evidence covers only a synthetic single-page fixture.
- **REQUIRES EXPERIMENT:** OCR quality, CPU time, memory, throughput, cold-start and language coverage on representative industrial reports and drawings. No benchmark metric is claimed.
- **REQUIRES PRODUCTION HARDENING:** Run untrusted PDF rendering/OCR in a bounded worker with page-count, pixel-count, memory, CPU and wall-clock limits. No such isolation is claimed by this milestone.

### References reviewed 9 December 2026

| Source | Supports | Decision / limitation |
|---|---|---|
| [RapidOCR on PyPI](https://pypi.org/project/rapidocr/), RapidAI; version metadata reviewed 2026-12-09 | RapidOCR 3.10.1 package version and Apache-2.0 package license | Pin is used in the optional requirements file; package metadata does not establish application accuracy. |
| [RapidOCR installation guide](https://rapidai.github.io/RapidOCRDocs/main/en/install_usage/rapidocr/install/) and [usage guide](https://rapidai.github.io/RapidOCRDocs/main/en/install_usage/rapidocr/usage/), RapidAI; accessed 2026-12-09 | Local engine installation and output structure including detection boxes, text and scores | Scores are shown only as raw engine values; no calibration or PRAMREKHA quality result is inferred. |
| [pypdfium2 on PyPI](https://pypi.org/project/pypdfium2/), pypdfium2 maintainers; version metadata reviewed 2026-12-09 | Version 5.15.2 and package/dependency license information | Chosen to rasterize scanned pages; dependency notices and distribution terms require release review. |
| [ONNX Runtime on PyPI](https://pypi.org/project/onnxruntime/), Microsoft; version metadata reviewed 2026-12-09 | Runtime package and MIT license metadata | Optional CPU runtime; no GPU requirement is introduced. |
| [PyMuPDF OCR documentation](https://pymupdf.readthedocs.io/en/latest/ocr/index.html), Artifex; accessed 2026-12-09 | OCR support requires a separate Tesseract installation and can be applied to image-only pages | Useful alternative; not selected because the first adapter uses RapidOCR. Documentation examples are not treated as PRAMREKHA benchmark evidence. |
| [PyMuPDF licensing](https://pymupdf.io/licensing), Artifex; accessed 2026-12-09 | AGPLv3 or commercial licensing path | Remains a candidate only after licensing and region-locator needs are reviewed. |

### Verification record

On 2026-12-09, `tests/test_pdf_ocr.py` plus born-digital PDF and migration regressions passed: **5 passed**. The complete backend suite then passed **49 tests**; frontend **9 tests** and the production build passed. Disposable browser workflow used UI `localhost:5190`, API `127.0.0.1:8022`, database `.qa-temp/ocr-e2e/ocr.db` and source directory `.qa-temp/ocr-e2e/sources`. A summary-count defect discovered in that workflow was fixed and visually rechecked. The protected root database was not used.

