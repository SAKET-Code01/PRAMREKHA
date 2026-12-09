# User Manual

Prototype use only. Keep the unauthenticated API bound to loopback.

## Install and start

Prerequisites: Python 3.10+ and Node/npm. In PowerShell from repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn apps.api.main:app --host 127.0.0.1 --reload
```

In another terminal:

```powershell
cd apps/web
npm install
npm run dev
```

Open Vite's printed local URL (normally localhost:5173); API docs at `http://127.0.0.1:8000/docs`. Startup runs Alembic migrations and seeds synthetic case data. For an isolated instance set `PRAMREKHA_DATABASE_URL` to a disposable SQLite file and `PRAMREKHA_SOURCE_DIR` to a separate directory before starting API. Do not point tests at the root DB.

## Operate current application

Dashboard lists available projects. Create a project using the project form; expected result is it appears in project selection. Select it and register an entity with type, label and unique identifier. CSV rows link only when entity_id exactly casefold-matches a registered identifier; unmatched values remain unlinked, and later registration can resolve exact matches.

Upload `.csv` (maximum 5 MiB) with headers `entity_id,predicate_id,value`; optional columns are `unit,timestamp`. Successful rows become pending claims tied to the retained original file and SHA-256. Review each candidate using confirm/reject/defer controls. Confirmed claims can be selected for comparison. Assessment is meaningful only for same project/entity/predicate and identical explicit timestamp with supported numeric temperature units. Result states compatibility or contradiction using the demo 0.05 °C threshold; it is not an engineering acceptance limit.

Upload `.json` (maximum 5 MiB) from Sources. It must be valid UTF-8 JSON with an object or array root. Preview finds nested objects with direct, non-empty `entity_id`, `predicate_id`, and `value` fields; optional `unit` and `timestamp` are retained. Select eligible records explicitly, then create claims. Claims remain pending and include the record JSON Pointer, field member pointers, source ID and original SHA-256. Duplicate object keys and non-finite numeric values are rejected. Preview shows up to 1000 candidates and reports when it is truncated. Entity association occurs only on an exact case-normalized registered identifier. The hash checks stored bytes against the registered value; it does not establish authorship or measurement correctness.

Use claim/source navigation to inspect CSV value-cell provenance; source content is served from retained bytes. Refresh reloads server state according to historical browser reports.

PDF upload supports bounded born-digital page text. Open source/page reader to inspect extracted page text. It creates zero claims; scanned pages may be partial because OCR is not available.

## Errors and recovery

Check API health at `/health`; inspect frontend error text and API `/docs`. Common causes: missing required CSV headers, malformed/invalid UTF-8 CSV, file over limit, unknown project/source/claim, duplicate entity identifier, unsupported file type, encrypted/malformed PDF, or CORS origin mismatch. Correct the input or configure `PRAMREKHA_CORS_ORIGINS`, restart API, and retry. Preserve original files and database when diagnosing. Exact UI labels may change; browser verification is historical, so consult current app.

## Limitations

No authentication/authorization, OCR, image/drawing/audio/video processing, PDF claim authoring, interval temporal reasoning, production deployment guarantee or PostgreSQL validation. Several navigation concepts in proposed designs may not have separate data-backed pages.

Upload a `.docx` from Sources. The original is retained and hash-checked. PRAMREKHA previews non-empty body paragraphs and table cells in document order. Select a block and enter the entity, ontology property and human-reviewed claim value; optional unit and source time may be supplied. The backend checks the selected excerpt and locator against the retained file before creating a Pending Review claim. Review it through the Review Queue, then use Open original DOCX evidence to inspect its paragraph or table-cell locator, exact excerpt and SHA-256. This workflow does not automatically infer claims from Word prose. Images, headers/footers, footnotes, tracked changes, layout and OCR are not included.
