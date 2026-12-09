import csv
import hashlib
import io
import json
import math
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from starlette.concurrency import run_in_threadpool
from openpyxl import load_workbook
from docx import Document as open_docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph as DocxParagraph
from docx.table import Table as DocxTable

from backend.infrastructure.persistence.database import SessionLocal
from backend.infrastructure.persistence.models import ActivityRow, ClaimRow, EntityRow, ProjectRow, SourcePageArtifactRow, SourceRow
from backend.modules.projects.pdf_extraction import MAX_PDF_BYTES, PdfInputError, extract_pdf_pages
from backend.modules.projects.source_metadata import SOURCE_DIR, source_list_item
from backend.modules.projects.schemas import ProjectCreate, ProjectOut
from backend.ai_gateway.providers import ProviderError
from backend.ai_gateway.service import extract as ai_extract
from backend.modules.assessment.service import POLICY_VERSION

router = APIRouter(tags=["projects"])
MAX_CSV_BYTES = 5 * 1024 * 1024
MAX_TXT_BYTES = 5 * 1024 * 1024
MAX_XLSX_BYTES = 10 * 1024 * 1024
MAX_XLSX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_XLSX_MEMBERS = 10000
MAX_JSON_BYTES = 5 * 1024 * 1024
MAX_DOCX_BYTES = 10 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_DOCX_MEMBERS = 10000
JSON_CORE_FIELDS = ("entity_id", "predicate_id", "value")
MAX_JSON_PREVIEW_RECORDS = 1000
MAX_DOCX_PREVIEW_BLOCKS = 2000
MAX_IMAGE_BYTES = 10 * 1024 * 1024
SYNTHETIC_PROJECT_ID = "pramrekha-demo-project"


class PdfEvidenceClaimIn(BaseModel):
    project_id: str
    entity_id: str
    predicate_id: str = Field(min_length=1, max_length=120)
    value: str = Field(min_length=1, max_length=255)
    unit: str | None = Field(default=None, max_length=50)
    timestamp: str | None = Field(default=None, max_length=100)
    operating_conditions: dict[str, str | None] | None = None
    page_number: int = Field(ge=1)
    excerpt: str = Field(min_length=1, max_length=12000)
    start_offset: int = Field(ge=0)
    end_offset: int = Field(ge=1)

class TextEvidenceClaimIn(BaseModel):
    project_id: str
    entity_id: str
    predicate_id: str = Field(min_length=1, max_length=120)
    value: str = Field(min_length=1, max_length=255)
    unit: str | None = Field(default=None, max_length=50)
    timestamp: str | None = Field(default=None, max_length=100)
    operating_conditions: dict[str, str | None] | None = None
    excerpt: str = Field(min_length=1, max_length=12000)
    start_offset: int = Field(ge=0)
    end_offset: int = Field(ge=1)

class DocxEvidenceClaimIn(BaseModel):
    entity_id: str = Field(min_length=1, max_length=36)
    predicate_id: str = Field(min_length=1, max_length=120)
    value: str = Field(min_length=1, max_length=255)
    unit: str | None = Field(default=None, max_length=50)
    timestamp: str | None = Field(default=None, max_length=100)
    operating_conditions: dict[str, str | None] | None = None
    locator: dict
    excerpt: str = Field(min_length=1, max_length=12000)


def _parse_operating_conditions(raw: object) -> dict[str, str]:
    """Normalize operating conditions from dicts, JSON objects, or key=value text."""
    if raw is None:
        return {}
    if isinstance(raw, dict):
        parsed: dict[str, str] = {}
        for key, item in raw.items():
            clean_key = str(key).strip()
            if not clean_key or item is None:
                continue
            if not isinstance(item, (str, int, float, bool)):
                raise ValueError("Operating condition values must be scalar.")
            clean_val = str(item).strip()
            if clean_val:
                parsed[clean_key] = clean_val
        return parsed
    if isinstance(raw, str):
        text = raw.strip()
        if not text:
            return {}
        if text.startswith("{"):
            try:
                loaded = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ValueError("Operating conditions JSON is invalid.") from exc
            if not isinstance(loaded, dict):
                raise ValueError("Operating conditions JSON must be an object.")
            return _parse_operating_conditions(loaded)
        if "=" in text:
            segments = [seg.strip() for seg in text.split(";") if seg.strip()]
            if segments and all("=" in seg and seg.split("=", 1)[0].strip() for seg in segments):
                return {
                    seg.split("=", 1)[0].strip(): seg.split("=", 1)[1].strip()
                    for seg in segments
                    if seg.split("=", 1)[1].strip()
                }
        return {"condition": text}
    raise ValueError("Operating conditions must be a JSON object or text.")


def _docx_blocks(content: bytes) -> tuple[list[dict], int]:
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            if len(members) > MAX_DOCX_MEMBERS or sum(item.file_size for item in members) > MAX_DOCX_UNCOMPRESSED_BYTES:
                raise ValueError("DOCX package exceeds safe expansion limits.")
            names = {item.filename for item in members}
            if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                raise ValueError("Missing required Word document parts.")
            if any(name.startswith("word/vbaProject") for name in names):
                raise ValueError("Macro-enabled packages are unsupported.")
        document = open_docx(io.BytesIO(content))
        blocks = []
        paragraph_index = 0
        table_index = 0
        block_index = 0
        for child in document.element.body.iterchildren():
            if child.tag == qn("w:p"):
                paragraph = DocxParagraph(child, document)
                text = paragraph.text
                if text.strip():
                    blocks.append({"block_index": block_index, "kind": "paragraph", "locator": {"kind": "docx_paragraph", "paragraph_index": paragraph_index, "block_index": block_index}, "style": paragraph.style.name if paragraph.style else None, "text": text})
                    block_index += 1
                paragraph_index += 1
            elif child.tag == qn("w:tbl"):
                table = DocxTable(child, document)
                for row_index, row in enumerate(table.rows):
                    for column_index, cell in enumerate(row.cells):
                        text = cell.text
                        if text.strip():
                            locator = {"kind": "docx_table_cell", "table_index": table_index, "row_index": row_index, "column_index": column_index, "block_index": block_index}
                            blocks.append({"block_index": block_index, "kind": "table_cell", "locator": locator, "style": None, "text": text})
                            block_index += 1
                table_index += 1
        return blocks, block_index
    except Exception as exc:
        raise HTTPException(422, detail={"code": "DOCX_INVALID", "message": "DOCX package is malformed, unsupported, or exceeds safe expansion limits."}) from exc


def _verified_docx(source: SourceRow) -> tuple[bytes, list[dict], int]:
    if source.media_type != "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or not source.storage_path:
        raise HTTPException(415, detail={"code": "DOCX_SOURCE_REQUIRED", "message": "Source is not an available DOCX file."})
    path = Path(source.storage_path).resolve()
    if SOURCE_DIR not in path.parents or not path.is_file():
        raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original DOCX content is unavailable."})
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != source.sha256:
        raise HTTPException(409, detail={"code": "SOURCE_HASH_MISMATCH", "message": "Stored DOCX bytes do not match the registered source hash."})
    blocks, count = _docx_blocks(content)
    return content, blocks, count


@router.post("/projects/{project_id}/sources/upload-docx", status_code=201)
async def upload_docx(project_id: str, file: UploadFile = File(...)) -> dict:
    media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if not (file.filename or "").lower().endswith(".docx") or file.content_type not in {media_type, "application/octet-stream", None}:
        raise HTTPException(415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Upload a .docx Word document; macro-enabled documents are unsupported."})
    content = await file.read(MAX_DOCX_BYTES + 1)
    if len(content) > MAX_DOCX_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "DOCX files are limited to 10 MiB."})
    blocks, count = _docx_blocks(content)
    with SessionLocal() as session:
        if not session.get(ProjectRow, project_id):
            raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
    source_id = str(uuid4()); digest = hashlib.sha256(content).hexdigest(); filename = Path(file.filename or "evidence.docx").name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    path = (SOURCE_DIR / f"{source_id}.docx").resolve()
    if SOURCE_DIR not in path.parents:
        raise HTTPException(400, detail={"code": "INVALID_SOURCE_PATH", "message": "Invalid source path."})
    path.write_bytes(content)
    try:
        with SessionLocal() as session:
            session.add(SourceRow(id=source_id, project_id=project_id, name=filename, media_type=media_type, sha256=digest, storage_path=str(path), processing_status="succeeded", description="Original DOCX retained; paragraphs and table cells remain reviewable evidence blocks."))
            session.add(ActivityRow(id=str(uuid4()), kind="ingest", used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps([source_id])))
            session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"source_id": source_id, "project_id": project_id, "filename": filename, "sha256": digest, "size_bytes": len(content), "block_count": count, "preview_truncated": count > MAX_DOCX_PREVIEW_BLOCKS, "processing_status": "succeeded", "extractor": {"name": "python-docx", "version": "runtime"}, "warnings": []}


@router.get("/sources/{source_id}/docx-preview")
def preview_docx(source_id: str) -> dict:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        _, blocks, count = _verified_docx(source)
        return {"source_id": source.id, "project_id": source.project_id, "filename": source.name, "sha256": source.sha256, "block_count": count, "preview_truncated": count > MAX_DOCX_PREVIEW_BLOCKS, "blocks": blocks[:MAX_DOCX_PREVIEW_BLOCKS]}


@router.post("/sources/{source_id}/docx-claims", status_code=201)
def create_docx_claim(source_id: str, request: DocxEvidenceClaimIn) -> dict:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        _, blocks, _ = _verified_docx(source)
        match = next((block for block in blocks if block["locator"] == request.locator), None)
        if match is None or match["text"] != request.excerpt:
            raise HTTPException(422, detail={"code": "DOCX_LOCATOR_MISMATCH", "message": "Selected block locator and excerpt must match the retained DOCX content."})
        entity = session.get(EntityRow, request.entity_id)
        if not entity or entity.project_id != source.project_id:
            raise HTTPException(422, detail={"code": "ENTITY_PROJECT_MISMATCH", "message": "Entity must belong to the source project."})
        claim_id = str(uuid4())
        locator = {"kind": match["kind"], "source_id": source.id, "source_filename": source.name, "source_sha256": source.sha256,
                   **request.locator, "quote": request.excerpt, "locator_status": "verified", "extractor": "python-docx"}
        conditions = _parse_operating_conditions(request.operating_conditions)
        if conditions:
            locator["operating_conditions"] = conditions
        session.add(ClaimRow(id=claim_id, project_id=source.project_id, entity_id=entity.id, source_id=source.id, predicate_id=request.predicate_id,
                             value_raw=request.value, unit_raw=request.unit, valid_time=request.timestamp, locator_kind=match["kind"],
                             locator_json=json.dumps(locator, ensure_ascii=False), claim_origin="human_authored", review_status="pending"))
        session.add(ActivityRow(id=str(uuid4()), kind="create_claim", used_ids_json=json.dumps([source.id, entity.id]), generated_ids_json=json.dumps([claim_id])))
        session.commit()
        return {"id": claim_id, "review_status": "pending", "locator": locator}

def _verified_txt(source: SourceRow) -> tuple[Path, str]:
    if source.media_type != "text/plain" or not source.storage_path:
        raise HTTPException(415, detail={"code":"TXT_SOURCE_REQUIRED","message":"Source is not an available TXT file."})
    path = Path(source.storage_path).resolve()
    if SOURCE_DIR not in path.parents or not path.is_file():
        raise HTTPException(404, detail={"code":"SOURCE_CONTENT_UNAVAILABLE","message":"Original TXT content is unavailable."})
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != source.sha256:
        raise HTTPException(409, detail={"code":"SOURCE_HASH_MISMATCH","message":"Stored TXT bytes do not match the registered source hash."})
    try:
        return path, content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(409, detail={"code":"TXT_ENCODING_INVALID","message":"Stored TXT is not valid UTF-8."}) from exc

@router.post("/projects/{project_id}/sources/upload-txt", status_code=201)
async def upload_txt(project_id: str, file: UploadFile = File(...)) -> dict:
    if not (file.filename or "").lower().endswith(".txt") or file.content_type not in {"text/plain", "application/octet-stream", None}:
        raise HTTPException(415, detail={"code":"UNSUPPORTED_MEDIA_TYPE","message":"Upload a UTF-8 .txt file."})
    content = await file.read(MAX_TXT_BYTES + 1)
    if len(content) > MAX_TXT_BYTES:
        raise HTTPException(413, detail={"code":"FILE_TOO_LARGE","message":"TXT files are limited to 5 MiB."})
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(422, detail={"code":"TXT_INVALID_ENCODING","message":"TXT must be encoded as UTF-8."}) from exc
    if not text.strip():
        raise HTTPException(422, detail={"code":"TXT_EMPTY","message":"TXT contains no readable text."})
    source_id = str(uuid4()); digest = hashlib.sha256(content).hexdigest(); safe_name = Path(file.filename).name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    stored_path = (SOURCE_DIR / f"{source_id}.txt").resolve()
    stored_path.write_bytes(content)
    try:
        with SessionLocal() as session:
            if not session.get(ProjectRow, project_id): raise HTTPException(404, detail={"code":"PROJECT_NOT_FOUND","message":"Project not found."})
            session.add(SourceRow(id=source_id,project_id=project_id,name=safe_name,media_type="text/plain",sha256=digest,storage_path=str(stored_path),processing_status="succeeded",description="User-uploaded UTF-8 TXT; extracted text retains exact decoded character offsets."))
            session.add(ActivityRow(id=str(uuid4()),kind="ingest",used_ids_json=json.dumps([source_id]),generated_ids_json=json.dumps([source_id])))
            session.commit()
    except Exception:
        stored_path.unlink(missing_ok=True); raise
    return {"source_id":source_id,"project_id":project_id,"filename":safe_name,"sha256":digest,"size_bytes":len(content),"processing_status":"succeeded","character_count":len(text),"extractor":{"name":"utf-8-decoder","version":"1"},"warnings":[]}

@router.get("/sources/{source_id}/text")
def get_source_text(source_id: str) -> dict:
    with SessionLocal() as session:
        source=session.get(SourceRow,source_id)
        if not source: raise HTTPException(404,detail={"code":"SOURCE_NOT_FOUND","message":"Source not found."})
        _, text = _verified_txt(source)
        return {"source_id":source.id,"project_id":source.project_id,"filename":source.name,"sha256":source.sha256,"text":text,"character_count":len(text),"verification_status":"verified","extractor":{"name":"utf-8-decoder","version":"1"}}

@router.post("/sources/{source_id}/text-claims",status_code=201)
def create_text_evidence_claim(source_id: str, request: TextEvidenceClaimIn) -> dict:
    if request.end_offset <= request.start_offset or request.end_offset-request.start_offset != len(request.excerpt):
        raise HTTPException(422,detail={"code":"TXT_LOCATOR_INVALID","message":"Offsets must be zero-based, end-exclusive, and match the excerpt length."})
    with SessionLocal() as session:
        source=session.get(SourceRow,source_id)
        if not source: raise HTTPException(404,detail={"code":"SOURCE_NOT_FOUND","message":"Source not found."})
        if source.project_id != request.project_id: raise HTTPException(422,detail={"code":"PROJECT_SOURCE_MISMATCH","message":"TXT source does not belong to the selected project."})
        _, text = _verified_txt(source)
        if request.end_offset>len(text) or text[request.start_offset:request.end_offset] != request.excerpt:
            raise HTTPException(422,detail={"code":"TXT_LOCATOR_MISMATCH","message":"Excerpt does not match the verified source at the supplied offsets."})
        entity=session.get(EntityRow,request.entity_id)
        if not entity or entity.project_id != request.project_id: raise HTTPException(422,detail={"code":"ENTITY_PROJECT_MISMATCH","message":"Entity must belong to the selected project."})
        claim_id=str(uuid4()); locator={"kind":"txt_text_span","source_id":source_id,"source_filename":source.name,"source_sha256":source.sha256,"start_offset":request.start_offset,"end_offset":request.end_offset,"quote":request.excerpt,"locator_status":"verified","extraction_method":"utf-8-decoder/1"}
        conditions = _parse_operating_conditions(request.operating_conditions)
        if conditions:
            locator["operating_conditions"] = conditions
        session.add(ClaimRow(id=claim_id,project_id=request.project_id,entity_id=request.entity_id,source_id=source_id,predicate_id=request.predicate_id,value_raw=request.value,unit_raw=request.unit,valid_time=request.timestamp,locator_kind="txt_text_span",locator_json=json.dumps(locator),claim_origin="human_authored",review_status="pending"))
        session.add(ActivityRow(id=str(uuid4()),kind="create_claim",used_ids_json=json.dumps([source_id,request.entity_id]),generated_ids_json=json.dumps([claim_id])))
        session.commit()
        return {"id":claim_id,"review_status":"pending","locator":locator}


def _verified_pdf_path(source: SourceRow) -> Path:
    if source.media_type != "application/pdf":
        raise HTTPException(415, detail={"code": "PDF_SOURCE_REQUIRED", "message": "Source is not a PDF."})
    if not source.storage_path:
        raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original PDF content is unavailable."})
    path = Path(source.storage_path).resolve()
    if SOURCE_DIR not in path.parents or not path.is_file():
        raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original PDF content is unavailable."})
    if hashlib.sha256(path.read_bytes()).hexdigest() != source.sha256:
        raise HTTPException(409, detail={"code": "SOURCE_HASH_MISMATCH", "message": "Stored PDF bytes do not match the registered source hash."})
    return path


def _column_name(index: int) -> str:
    """Return the 1-based spreadsheet-style column label for a CSV index."""
    label = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        label = chr(65 + remainder) + label
    return label


def _csv_field_locator(*, source_id: str, filename: str, row_number: int,
                       column_name: str | None, column_indexes: list[int],
                       row: list[str], sheet_name: str | None = None) -> dict | None:
    """Build a replayable CSV cell reference, or None for an absent/ambiguous field."""
    if column_name is None or len(column_indexes) != 1:
        return None
    column_index = column_indexes[0]
    if column_index >= len(row):
        return None
    return {
        "kind": "csv_cell", "source_id": source_id, "source_filename": filename,
        "sheet_name": sheet_name, "row_number": row_number,
        "column_name": column_name, "column_index": column_index + 1,
        "cell_coordinate": f"{_column_name(column_index + 1)}{row_number}",
        "cell_value": row[column_index], "locator_status": "verified",
    }


def _csv_payload(content: bytes, filename: str) -> tuple[list[str], list[list[str]]]:
    """Parse retained source bytes for a CSV preview without trusting DB locator text."""
    text = content.decode("utf-8-sig")
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    rows = list(reader)
    if not rows:
        return [], []
    return rows[0], rows[1:]


@router.get("/projects", response_model=list[ProjectOut])
def list_projects() -> list[ProjectOut]:
    with SessionLocal() as session:
        projects = session.scalars(select(ProjectRow).order_by(ProjectRow.name)).all()
        return [ProjectOut(
            id=p.id, name=p.name, description=p.description,
            source_count=session.scalar(select(func.count()).select_from(SourceRow).where(SourceRow.project_id == p.id)) or 0,
            entity_count=session.scalar(select(func.count()).select_from(EntityRow).where(EntityRow.project_id == p.id)) or 0,
            claim_count=session.scalar(select(func.count()).select_from(ClaimRow).where(ClaimRow.project_id == p.id)) or 0,
            data_origin="synthetic_fixture" if p.id == SYNTHETIC_PROJECT_ID else "user_created",
        ) for p in projects]


@router.post("/projects", response_model=ProjectOut, status_code=201)
def create_project(request: ProjectCreate) -> ProjectOut:
    project_id = str(uuid4())
    with SessionLocal() as session:
        project = ProjectRow(id=project_id, name=request.name, description=request.description)
        session.add(project)
        session.add(ActivityRow(
            id=str(uuid4()), kind="create_project", used_ids_json="[]",
            generated_ids_json=json.dumps([project_id]),
        ))
        session.commit()
        return ProjectOut(
            id=project_id, name=project.name, description=project.description,
            source_count=0, entity_count=0, claim_count=0, data_origin="user_created",
        )


@router.get("/projects/{project_id}/sources")
def list_sources(project_id: str) -> list[dict]:
    with SessionLocal() as session:
        if not session.get(ProjectRow, project_id):
            raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found"})
        rows = session.scalars(select(SourceRow).where(SourceRow.project_id == project_id).order_by(SourceRow.name)).all()
        return [source_list_item(session, s) for s in rows]


@router.get("/sources")
def sources(project_id: str | None = None) -> list[dict]:
    with SessionLocal() as session:
        query = select(SourceRow).order_by(SourceRow.name)
        if project_id:
            query = query.where(SourceRow.project_id == project_id)
        rows = session.scalars(query).all()
        return [source_list_item(session, s) for s in rows]


@router.get("/sources/{source_id}")
def get_source(source_id: str) -> dict:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found"})
        return source_list_item(session, source)


@router.get("/sources/{source_id}/content")
def get_source_content(source_id: str) -> FileResponse:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found"})
        if not source.storage_path:
            raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original content is not available for this fixture source."})
        if source.media_type == "application/pdf":
            path = _verified_pdf_path(source)
            return FileResponse(path, media_type=source.media_type, filename=source.name)
        path = Path(source.storage_path).resolve()
        if SOURCE_DIR not in path.parents or not path.is_file():
            raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original content is unavailable."})
        return FileResponse(path, media_type=source.media_type, filename=source.name)


@router.get("/sources/{source_id}/csv-preview")
def get_csv_preview(source_id: str) -> dict:
    """Return parsed original CSV cells only when the retained bytes match the source hash."""
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found"})
        if source.media_type != "text/csv" or not source.storage_path:
            raise HTTPException(415, detail={"code": "CSV_PREVIEW_UNAVAILABLE", "message": "CSV preview is unavailable for this source."})
        path = Path(source.storage_path).resolve()
        if SOURCE_DIR not in path.parents or not path.is_file():
            raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original content is unavailable."})
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != source.sha256:
            raise HTTPException(409, detail={"code": "SOURCE_HASH_MISMATCH", "message": "Stored source bytes do not match the registered source hash."})
        try:
            headers, rows = _csv_payload(content, source.name)
        except (UnicodeDecodeError, csv.Error) as exc:
            raise HTTPException(422, detail={"code": "CSV_INVALID", "message": "Stored source cannot be parsed for preview."}) from exc
        return {"source_id": source_id, "filename": source.name, "sha256": source.sha256, "headers": headers, "rows": [{"row_number": number, "values": row} for number, row in enumerate(rows, start=2)]}


@router.get("/claims")
def list_claims(project_id: str | None = None, entity_id: str | None = None) -> list[dict]:
    from backend.infrastructure.persistence.models import ClaimRow

    with SessionLocal() as session:
        query = select(ClaimRow).order_by(ClaimRow.created_at)
        if project_id:
            query = query.where(ClaimRow.project_id == project_id)
        if entity_id:
            query = query.where(ClaimRow.entity_id == entity_id)
        rows = session.scalars(query).all()
        return [{"id": c.id, "project_id": c.project_id, "entity_id": c.entity_id, "source_id": c.source_id, "predicate_id": c.predicate_id, "value_raw": c.value_raw, "unit_raw": c.unit_raw, "valid_time": c.valid_time, "locator_kind": c.locator_kind, "locator_json": c.locator_json, "claim_origin": c.claim_origin, "review_status": c.review_status} for c in rows]


@router.get("/capabilities")
def capabilities() -> dict:
    from importlib.util import find_spec
    from backend.ai_gateway.config import config as ai_config
    ocr_status = "available" if find_spec("rapidocr") and find_spec("pypdfium2") else "unavailable"
    pdf_scope = "Born-digital page text and local scanned-page OCR; OCR output remains review-required. No automatic claim creation or drawing interpretation."
    processors = [
        {"modality": "csv", "status": "available", "scope": "CSV with entity_id, predicate_id, value, optional unit and timestamp"},
        {"modality": "xlsx", "status": "available", "scope": "Selected worksheet rows with formula preservation, cell provenance, and explicit claim creation"},
        {"modality": "json", "status": "available", "scope": "Nested JSON object records selected by JSON Pointer; direct entity_id, predicate_id, and value fields"},
        {"modality": "docx", "status": "available", "scope": "Paragraph and table-cell extraction with structural locators and human-authored pending claims"},
        {"modality": "pdf", "status": "partial", "scope": pdf_scope, "ocr_status": ocr_status},
        {"modality": "image", "status": "available", "scope": "PNG, JPEG, and WebP originals; external AI extraction requires explicit confirmation"},
        {"modality": "timeseries", "status": "partial", "scope": "CSV point observations only"},
    ]
    ai_ready = ai_config.provider == "gemini" and bool(ai_config.api_key)
    return {
        "processors": processors,
        "ai_extraction": {
            "provider": ai_config.provider,
            "model": ai_config.model,
            "status": "available" if ai_ready else "requires_configuration",
            "external_processing_confirmation_required": True,
            "generated_claim_review_status": "pending",
        },
        "assessment": {"status": "available", "policy_version": POLICY_VERSION, "confidence": "not-calibrated"},
    }


XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
XLSX_REQUIRED_HEADERS = {"entity_id", "predicate_id", "value"}


def _json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _json_float(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError("JSON numbers must be finite.")
    return parsed


def _parse_json_bytes(content: bytes):
    try:
        document = json.loads(content.decode("utf-8-sig"), object_pairs_hook=_json_object, parse_float=_json_float,
                              parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"Invalid JSON constant: {value}")))
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        raise HTTPException(422, detail={"code": "JSON_INVALID", "message": "File must contain valid UTF-8 JSON without duplicate keys or non-standard numeric values."}) from exc
    if not isinstance(document, (dict, list)):
        raise HTTPException(422, detail={"code": "JSON_ROOT_UNSUPPORTED", "message": "JSON root must be an object or array."})
    return document


def _json_pointer_child(pointer: str, token: str | int) -> str:
    escaped = str(token).replace("~", "~0").replace("/", "~1")
    return f"{pointer}/{escaped}"


def _json_candidate_records(document) -> tuple[list[dict], int]:
    records: list[dict] = []
    total = 0
    stack = [(document, "")]
    while stack:
        node, pointer = stack.pop()
        if isinstance(node, dict):
            if any(field in node for field in JSON_CORE_FIELDS):
                total += 1
                if len(records) < MAX_JSON_PREVIEW_RECORDS:
                    fields = {key: value for key, value in node.items() if isinstance(key, str)}
                    missing = [field for field in JSON_CORE_FIELDS if not isinstance(node.get(field), (str, int, float)) or isinstance(node.get(field), bool) or not str(node.get(field)).strip()]
                    records.append({"pointer": pointer or "", "fields": fields, "eligible": not missing,
                                    "exclusion_reason": f"Missing or non-scalar required field(s): {', '.join(missing)}." if missing else None})
            for key, value in reversed(list(node.items())):
                stack.append((value, _json_pointer_child(pointer, key)))
        elif isinstance(node, list):
            for index in range(len(node) - 1, -1, -1):
                stack.append((node[index], _json_pointer_child(pointer, index)))
    return records, total


def _json_at_pointer(document, pointer: str):
    value = document
    if pointer == "":
        return value
    if not pointer.startswith("/"):
        raise KeyError(pointer)
    for raw in pointer[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def _verified_json(source: SourceRow):
    if source.media_type != "application/json" or not source.storage_path:
        raise HTTPException(415, detail={"code": "JSON_SOURCE_REQUIRED", "message": "Source is not an available JSON file."})
    path = Path(source.storage_path).resolve()
    if SOURCE_DIR not in path.parents or not path.is_file():
        raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original JSON content is unavailable."})
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != source.sha256:
        raise HTTPException(409, detail={"code": "SOURCE_HASH_MISMATCH", "message": "Stored JSON bytes do not match the registered source hash."})
    return _parse_json_bytes(content)


@router.post("/projects/{project_id}/sources/upload-json", status_code=201)
async def upload_json(project_id: str, file: UploadFile = File(...)) -> dict:
    if not (file.filename or "").lower().endswith(".json") or file.content_type not in {"application/json", "application/octet-stream", "text/plain", None}:
        raise HTTPException(415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Upload a UTF-8 .json file."})
    content = await file.read(MAX_JSON_BYTES + 1)
    if len(content) > MAX_JSON_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "JSON files are limited to 5 MiB."})
    document = _parse_json_bytes(content)
    records, total = _json_candidate_records(document)
    with SessionLocal() as session:
        if not session.get(ProjectRow, project_id):
            raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
    source_id = str(uuid4()); digest = hashlib.sha256(content).hexdigest(); name = Path(file.filename or "evidence.json").name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    path = (SOURCE_DIR / f"{source_id}.json").resolve()
    if SOURCE_DIR not in path.parents:
        raise HTTPException(400, detail={"code": "INVALID_SOURCE_PATH", "message": "Invalid source path."})
    path.write_bytes(content)
    try:
        with SessionLocal() as session:
            session.add(SourceRow(id=source_id, project_id=project_id, name=name, media_type="application/json", sha256=digest, storage_path=str(path), processing_status="succeeded", description="Original JSON retained; candidate records require explicit selection and human review."))
            session.add(ActivityRow(id=str(uuid4()), kind="ingest", used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps([source_id])))
            session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"source_id": source_id, "project_id": project_id, "filename": name, "sha256": digest, "size_bytes": len(content), "record_count": total, "preview_truncated": total > len(records), "processing_status": "succeeded", "extractor": {"name": "python-json", "version": "runtime"}, "warnings": []}


@router.get("/sources/{source_id}/json-preview")
def preview_json(source_id: str) -> dict:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        document = _verified_json(source)
        records, total = _json_candidate_records(document)
        return {"source_id": source.id, "project_id": source.project_id, "filename": source.name, "sha256": source.sha256,
                "record_count": total, "preview_truncated": total > len(records), "records": records}


@router.post("/sources/{source_id}/json-claims")
def create_json_claims(source_id: str, payload: dict):
    pointers = payload.get("record_pointers") if isinstance(payload, dict) else None
    if not isinstance(pointers, list) or not pointers or len(pointers) > MAX_JSON_PREVIEW_RECORDS or any(not isinstance(pointer, str) for pointer in pointers):
        raise HTTPException(422, detail={"code": "JSON_RECORDS_REQUIRED", "message": "Select between 1 and 1000 JSON record pointers."})
    if len(set(pointers)) != len(pointers):
        raise HTTPException(422, detail={"code": "JSON_RECORDS_DUPLICATE", "message": "Selected record pointers must be unique."})
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        document = _verified_json(source)
        candidates, total = _json_candidate_records(document)
        available = {record["pointer"] for record in candidates if record["eligible"]}
        if any(pointer not in available for pointer in pointers):
            raise HTTPException(422, detail={"code": "JSON_RECORD_INVALID", "message": "Every selected pointer must identify an eligible record in the retained JSON source."})
        activity_kind = "json_rec_" + hashlib.sha256(source_id.encode("utf-8")).hexdigest()[:16]
        prior = session.scalars(select(ActivityRow).where(ActivityRow.kind == activity_kind)).all()
        processed = {pointer for activity in prior for pointer in json.loads(activity.used_ids_json or "[]")}
        if processed.intersection(pointers):
            raise HTTPException(409, detail={"code": "JSON_RECORD_ALREADY_PROCESSED", "message": "One or more selected records have already been submitted for claim creation."})
        entities = {entity.identifier.casefold(): entity.id for entity in session.scalars(select(EntityRow).where(EntityRow.project_id == source.project_id)).all()}
        created, excluded = [], []
        for pointer in pointers:
            record = _json_at_pointer(document, pointer)
            entity = str(record["entity_id"]).strip(); predicate = str(record["predicate_id"]).strip(); value = str(record["value"]).strip()
            if not value:
                excluded.append({"pointer": pointer, "reason": "Required value is empty."})
                continue
            field_locators = {key: {"json_pointer": _json_pointer_child(pointer, key), "value": record[key], "locator_status": "verified"}
                              for key in ("entity_id", "predicate_id", "value", "unit", "timestamp", "operating_conditions", "conditions") if key in record}
            raw_conditions = record.get("operating_conditions") if "operating_conditions" in record else record.get("conditions")
            try:
                conditions = _parse_operating_conditions(raw_conditions)
            except ValueError as exc:
                raise HTTPException(422, detail={"code": "JSON_OPERATING_CONDITIONS_INVALID", "message": str(exc)}) from exc
            locator = {"kind": "json_pointer", "source_id": source.id, "source_filename": source.name, "source_sha256": source.sha256,
                       "json_pointer": pointer, "field_locators": field_locators, "quote": value, "locator_status": "verified"}
            if conditions:
                locator["operating_conditions"] = conditions
            claim = ClaimRow(id=str(uuid4()), project_id=source.project_id, entity_id=entities.get(entity.casefold()), source_id=source.id,
                             predicate_id=predicate, value_raw=value, unit_raw=str(record["unit"]).strip() if record.get("unit") is not None else None,
                             valid_time=str(record["timestamp"]).strip() if record.get("timestamp") is not None else None,
                             locator_kind="json_pointer", locator_json=json.dumps(locator, ensure_ascii=False), claim_origin="extracted", review_status="pending")
            session.add(claim); created.append(claim.id)
        session.add(ActivityRow(id=str(uuid4()), kind=activity_kind, used_ids_json=json.dumps(pointers), generated_ids_json=json.dumps(created)))
        session.commit()
        return {"source_id": source_id, "project_id": source.project_id, "created_claims": len(created), "claim_ids": created,
                "review_status": "pending", "processed_pointers": pointers, "excluded_records": excluded, "source_record_count": total}


def _xlsx_scalar(value):
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def _xlsx_source(source_id: str, worksheet: str | None = None):
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        if source.media_type != XLSX_MEDIA_TYPE or not source.storage_path:
            raise HTTPException(415, detail={"code": "XLSX_SOURCE_REQUIRED", "message": "Source is not an available XLSX workbook."})
        path = Path(source.storage_path).resolve()
        if SOURCE_DIR not in path.parents or not path.is_file():
            raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original XLSX content is unavailable."})
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != source.sha256:
            raise HTTPException(409, detail={"code": "SOURCE_HASH_MISMATCH", "message": "Stored XLSX bytes do not match the registered source hash."})
        project_id, filename, digest = source.project_id, source.name, source.sha256
    try:
        formula_book = load_workbook(io.BytesIO(content), read_only=True, data_only=False)
        cached_book = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        if worksheet is not None and worksheet not in formula_book.sheetnames:
            raise HTTPException(422, detail={"code": "XLSX_WORKSHEET_NOT_FOUND", "message": "Selected worksheet does not exist."})
        selected_names = [worksheet] if worksheet is not None else formula_book.sheetnames
        result = []
        for name in selected_names:
            ws, cached_ws = formula_book[name], cached_book[name]
            iterator, cached_iterator = ws.iter_rows(), cached_ws.iter_rows()
            header_cells = next(iterator, None)
            next(cached_iterator, None)
            if header_cells is None or all(c.value is None for c in header_cells):
                result.append({"name": name, "headers": [], "duplicate_headers": [], "claim_capable": False, "row_count": 0, "rows": []})
                continue
            headers = [str(cell.value).strip() if cell.value is not None else "" for cell in header_cells]
            counts = {header: headers.count(header) for header in set(headers) if header}
            indexes = {header: index for index, header in enumerate(headers) if header and counts[header] == 1}
            duplicates = sorted(header for header, count in counts.items() if count > 1)
            rows = []
            for row_number, row_cells in enumerate(iterator, start=2):
                cached_row = next(cached_iterator, ())
                if not any(cell.value is not None for cell in row_cells):
                    continue
                cells = []
                for index, cell in enumerate(row_cells):
                    formula = cell.value if cell.data_type == "f" else None
                    cached_value = cached_row[index].value if formula and index < len(cached_row) else None
                    cells.append({"column_index": index + 1, "header": headers[index] if index < len(headers) else "", "coordinate": cell.coordinate, "value": None if formula else _xlsx_scalar(cell.value), "formula": formula, "cached_value": _xlsx_scalar(cached_value), "cached_value_available": cached_value is not None if formula else None})
                claim_candidate = bool(XLSX_REQUIRED_HEADERS.issubset(indexes) and all(not (index < len(row_cells) and row_cells[index].data_type == "f") for index in (indexes[h] for h in XLSX_REQUIRED_HEADERS)))
                rows.append({"row_number": row_number, "cells": cells, "claim_candidate": claim_candidate})
            result.append({"name": name, "headers": headers, "duplicate_headers": duplicates, "claim_capable": XLSX_REQUIRED_HEADERS.issubset(indexes), "row_count": len(rows), "rows": rows})
        formula_book.close()
        cached_book.close()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(422, detail={"code": "XLSX_INVALID", "message": "Workbook is invalid or unreadable."}) from exc
    return project_id, filename, digest, result


@router.post("/projects/{project_id}/sources/upload-xlsx", status_code=201)
async def upload_xlsx(project_id: str, file: UploadFile = File(...)) -> dict:
    if not (file.filename or "").lower().endswith(".xlsx"):
        raise HTTPException(415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Upload an .xlsx workbook."})
    content = await file.read(MAX_XLSX_BYTES + 1)
    if len(content) > MAX_XLSX_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "XLSX files are limited to 10 MiB."})
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            if len(members) > MAX_XLSX_MEMBERS or sum(item.file_size for item in members) > MAX_XLSX_UNCOMPRESSED_BYTES:
                raise ValueError("Workbook package exceeds safe expansion limits.")
        book = load_workbook(io.BytesIO(content), read_only=True, data_only=False)
        if not book.worksheets:
            raise ValueError("Workbook has no worksheets.")
        sheets = []
        for ws in book.worksheets:
            header_cells = next(ws.iter_rows(), None)
            headers = [str(c.value).strip() if c.value is not None else "" for c in header_cells or ()]
            counts = {h: headers.count(h) for h in set(headers) if h}
            duplicates = sorted(h for h, count in counts.items() if count > 1)
            indexes = {h for h, count in counts.items() if count == 1}
            row_count = sum(1 for row in ws.iter_rows(min_row=2) if any(c.value is not None for c in row)) if headers and any(headers) else 0
            sheets.append({"name": ws.title, "headers": headers, "duplicate_headers": duplicates, "claim_capable": XLSX_REQUIRED_HEADERS.issubset(indexes), "row_count": row_count})
        book.close()
    except Exception as exc:
        raise HTTPException(422, detail={"code": "XLSX_INVALID", "message": "Workbook is invalid or unreadable."}) from exc
    with SessionLocal() as session:
        if not session.get(ProjectRow, project_id):
            raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
    source_id = str(uuid4())
    digest = hashlib.sha256(content).hexdigest()
    name = Path(file.filename or "evidence.xlsx").name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    path = (SOURCE_DIR / f"{source_id}.xlsx").resolve()
    if SOURCE_DIR not in path.parents:
        raise HTTPException(400, detail={"code": "INVALID_SOURCE_PATH", "message": "Invalid source path."})
    path.write_bytes(content)
    try:
        with SessionLocal() as session:
            session.add(SourceRow(id=source_id, project_id=project_id, name=name, media_type=XLSX_MEDIA_TYPE, sha256=digest, storage_path=str(path), processing_status="succeeded", description="Original XLSX workbook retained; claims are created per selected worksheet."))
            session.add(ActivityRow(id=str(uuid4()), kind="ingest", used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps([source_id])))
            session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"source_id": source_id, "project_id": project_id, "filename": name, "sha256": digest, "worksheets": sheets, "processing_status": "succeeded", "extractor": {"name": "openpyxl", "version": "runtime"}, "warnings": []}


@router.get("/sources/{source_id}/xlsx-preview")
def preview_xlsx(source_id: str, worksheet: str):
    project_id, filename, digest, sheets = _xlsx_source(source_id, worksheet)
    return {"source_id": source_id, "project_id": project_id, "filename": filename, "sha256": digest, "worksheet": sheets[0]}


@router.post("/sources/{source_id}/xlsx-claims")
def create_xlsx_claims(source_id: str, payload: dict):
    worksheet = payload.get("worksheet") if isinstance(payload, dict) else None
    if not isinstance(worksheet, str) or not worksheet:
        raise HTTPException(422, detail={"code": "XLSX_WORKSHEET_REQUIRED", "message": "Select a worksheet before creating claims."})
    project_id, filename, digest, sheets = _xlsx_source(source_id, worksheet)
    sheet = sheets[0]
    if not sheet["claim_capable"]:
        raise HTTPException(422, detail={"code": "XLSX_HEADERS_INVALID", "message": "Worksheet needs unique entity_id, predicate_id, and value headers."})
    with SessionLocal() as session:
        existing = session.scalars(select(ClaimRow).where(ClaimRow.source_id == source_id)).all()
        if any(json.loads(c.locator_json or "{}").get("sheet_name") == worksheet for c in existing):
            raise HTTPException(409, detail={"code": "XLSX_CLAIMS_ALREADY_CREATED", "message": "Claims have already been created from this worksheet."})
        worksheet_activity_kind = "xlsx_sheet_" + hashlib.sha256(worksheet.encode("utf-8")).hexdigest()[:16]
        for activity in session.scalars(select(ActivityRow).where(ActivityRow.kind == worksheet_activity_kind)).all():
            if source_id in json.loads(activity.used_ids_json or "[]"):
                raise HTTPException(409, detail={"code": "XLSX_CLAIMS_ALREADY_CREATED", "message": "This worksheet has already been processed."})
        entities = {e.identifier.casefold(): e.id for e in session.scalars(select(EntityRow).where(EntityRow.project_id == project_id)).all()}
        indexes = {header: index for index, header in enumerate(sheet["headers"]) if header and sheet["headers"].count(header) == 1}
        created, excluded = [], []
        for row in sheet["rows"]:
            cells = {cell["header"]: cell for cell in row["cells"] if cell["header"] in indexes}
            required = [cells.get(key) for key in ("entity_id", "predicate_id", "value")]
            if any(cell is None or cell["formula"] for cell in required):
                excluded.append({"row_number": row["row_number"], "reason": "Required value missing or formula result unavailable."})
                continue
            entity, predicate, value = ("" if c["value"] is None else str(c["value"]).strip() for c in required)
            if not entity or not predicate or not value:
                excluded.append({"row_number": row["row_number"], "reason": "Required entity_id, predicate_id, or value is empty."})
                continue
            field_locators = {}
            for key in ("entity_id", "predicate_id", "value", "unit", "timestamp", "operating_conditions", "conditions"):
                cell = cells.get(key)
                if cell:
                    field_locators[key] = {"workbook": filename, "sheet_name": worksheet, "row_number": row["row_number"], "column_name": cell["header"], "column_index": cell["column_index"], "cell_coordinate": cell["coordinate"], "cell_value": "" if cell["value"] is None else str(cell["value"]), "formula": cell["formula"], "cached_value": cell["cached_value"], "cached_value_available": cell["cached_value_available"], "locator_status": "verified"}
            get = lambda key: "" if cells.get(key) is None or cells[key]["value"] is None else str(cells[key]["value"]).strip()
            try:
                conditions = _parse_operating_conditions(get("operating_conditions") or get("conditions") or None)
            except ValueError as exc:
                raise HTTPException(422, detail={"code": "XLSX_OPERATING_CONDITIONS_INVALID", "message": str(exc)}) from exc
            locator = {"kind": "xlsx_cell", "source_id": source_id, "source_filename": filename, "source_sha256": digest, "sheet_name": worksheet, "row_index": row["row_number"], "row_number": row["row_number"], "cell_coordinate": cells["value"]["coordinate"], "field_locators": field_locators, "quote": value, "locator_status": "verified"}
            if conditions:
                locator["operating_conditions"] = conditions
            claim = ClaimRow(id=str(uuid4()), project_id=project_id, entity_id=entities.get(entity.casefold()), source_id=source_id, predicate_id=predicate, value_raw=value, unit_raw=get("unit") or None, valid_time=get("timestamp") or None, locator_kind="xlsx_cell", locator_json=json.dumps(locator), claim_origin="extracted", review_status="pending")
            session.add(claim)
            created.append(claim.id)
        session.add(ActivityRow(id=str(uuid4()), kind=worksheet_activity_kind, used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps(created)))
        session.commit()
    return {"source_id": source_id, "project_id": project_id, "worksheet": worksheet, "created_claims": len(created), "claim_ids": created, "review_status": "pending", "excluded_rows": excluded}

@router.post("/projects/{project_id}/sources/upload-csv", status_code=201)
async def upload_csv(project_id: str, file: UploadFile = File(...)) -> dict:
    if file.content_type not in {"text/csv", "application/csv", "application/vnd.ms-excel", "application/octet-stream"} and not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Upload a CSV file."})
    content = await file.read(MAX_CSV_BYTES + 1)
    if len(content) > MAX_CSV_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "CSV files are limited to 5 MiB."})
    try:
        text = content.decode("utf-8-sig")
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        headers = next(reader, None)
        required = {"entity_id", "predicate_id", "value"}
        if not headers:
            raise ValueError("CSV must contain entity_id, predicate_id, and value headers.")
        header_indexes: dict[str, list[int]] = {}
        for index, header in enumerate(headers):
            header_indexes.setdefault(header.strip(), []).append(index)
        if not required.issubset(header_indexes):
            raise ValueError("CSV must contain entity_id, predicate_id, and value headers.")
        if any(len(header_indexes[name]) != 1 for name in required):
            raise ValueError("CSV required headers must be unique.")
        rows = []
        for record_number, row in enumerate(reader, start=2):
            # CSV row coordinates count parsed records; quoted embedded newlines
            # remain inside their cell and do not shift subsequent record rows.
            rows.append((record_number, row))
    except (UnicodeDecodeError, csv.Error, ValueError) as exc:
        raise HTTPException(422, detail={"code": "CSV_INVALID", "message": str(exc)}) from exc
    if not rows:
        raise HTTPException(422, detail={"code": "CSV_EMPTY", "message": "CSV has no data rows."})

    source_id = str(uuid4())
    digest = hashlib.sha256(content).hexdigest()
    safe_name = Path(file.filename or "evidence.csv").name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    stored_path = (SOURCE_DIR / f"{source_id}.csv").resolve()
    if SOURCE_DIR not in stored_path.parents:
        raise HTTPException(400, detail={"code": "INVALID_FILENAME", "message": "Invalid upload name."})
    stored_path.write_bytes(content)
    warnings: list[str] = []
    accepted = 0
    try:
        with SessionLocal() as session:
            if not session.get(ProjectRow, project_id):
                raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
            source = SourceRow(id=source_id, project_id=project_id, name=safe_name, media_type="text/csv", sha256=digest, storage_path=str(stored_path), processing_status="running", description="User-uploaded CSV; extracted candidates require human review.")
            session.add(source)
            entity_by_identifier = {e.identifier.casefold(): e.id for e in session.scalars(select(EntityRow).where(EntityRow.project_id == project_id)).all()}
            for index, row in rows:
                normalized = {
                    name: (row[column_indexes[0]] if column_indexes[0] < len(row) else "").strip()
                    for name, column_indexes in header_indexes.items() if len(column_indexes) == 1
                }
                entity_label = normalized.get("entity_id", "")
                predicate = normalized.get("predicate_id", "")
                value = normalized.get("value", "")
                if not entity_label or not predicate or not value:
                    warnings.append(f"Row {index} missing required value; skipped.")
                    continue
                fields = {}
                for field_name in ("entity_id", "predicate_id", "value", "unit", "timestamp"):
                    indexes = header_indexes.get(field_name, [])
                    fields[field_name] = _csv_field_locator(
                        source_id=source_id, filename=safe_name, row_number=index,
                        column_name=headers[indexes[0]] if len(indexes) == 1 else None,
                        column_indexes=indexes, row=row,
                    )
                cond_key = "operating_conditions" if "operating_conditions" in header_indexes else ("conditions" if "conditions" in header_indexes else None)
                if cond_key:
                    cond_indexes = header_indexes[cond_key]
                    fields["operating_conditions"] = _csv_field_locator(
                        source_id=source_id, filename=safe_name, row_number=index,
                        column_name=headers[cond_indexes[0]] if len(cond_indexes) == 1 else None,
                        column_indexes=cond_indexes, row=row,
                    )
                try:
                    conditions = _parse_operating_conditions(normalized.get(cond_key) if cond_key else None)
                except ValueError as exc:
                    raise HTTPException(422, detail={"code": "CSV_INVALID", "message": f"Row {index}: {exc}"}) from exc
                for col_name, col_val in normalized.items():
                    if col_val and (col_name.startswith("condition:") or col_name.startswith("condition_")):
                        key_part = col_name.split(":", 1)[1] if ":" in col_name else col_name[len("condition_"):]
                        if key_part.strip():
                            conditions[key_part.strip()] = col_val
                locator = {
                    "kind": "csv_cell", "row_index": index, "column_key": "value",
                    "source_id": source_id, "source_filename": safe_name,
                    "entity_mention": entity_label, "field_locators": fields,
                    "locator_status": "verified" if fields["value"] else "unverified",
                }
                if conditions:
                    locator["operating_conditions"] = conditions
                session.add(ClaimRow(
                    id=str(uuid4()), project_id=project_id, entity_id=entity_by_identifier.get(entity_label.casefold()), source_id=source_id,
                    predicate_id=predicate, value_raw=value, unit_raw=normalized.get("unit") or None,
                    valid_time=normalized.get("timestamp") or None, locator_kind="csv_cell", locator_json=json.dumps(locator),
                    claim_origin="extracted", review_status="pending",
                ))
                accepted += 1
            if accepted == 0:
                raise HTTPException(422, detail={"code": "NO_VALID_ROWS", "message": "No valid evidence rows were found."})
            source.processing_status = "partial" if warnings else "succeeded"
            activity_id = str(uuid4())
            session.add(ActivityRow(id=activity_id, kind="ingest", used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps([source_id])))
            session.commit()
    except Exception:
        # Keep file storage consistent with the relational transaction on failures.
        stored_path.unlink(missing_ok=True)
        raise
    return {"source_id": source_id, "project_id": project_id, "sha256": digest, "processing_status": "partial" if warnings else "succeeded", "candidate_claims": accepted, "warnings": warnings, "activity_id": activity_id}


@router.post("/projects/{project_id}/sources/upload-pdf", status_code=201)
async def upload_pdf(project_id: str, file: UploadFile = File(...)) -> dict:
    if file.content_type not in {"application/pdf", "application/octet-stream"} and not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Upload a PDF file."})
    content = await file.read(MAX_PDF_BYTES + 1)
    if len(content) > MAX_PDF_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "PDF files are limited to 10 MiB."})
    try:
        extraction = await run_in_threadpool(extract_pdf_pages, content)
    except PdfInputError as exc:
        raise HTTPException(exc.status_code, detail={"code": exc.code, "message": str(exc)}) from exc

    source_id = str(uuid4())
    digest = hashlib.sha256(content).hexdigest()
    safe_name = Path(file.filename or "evidence.pdf").name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    stored_path = (SOURCE_DIR / f"{source_id}.pdf").resolve()
    if SOURCE_DIR not in stored_path.parents:
        raise HTTPException(400, detail={"code": "INVALID_FILENAME", "message": "Invalid upload name."})
    stored_path.write_bytes(content)
    warnings = []
    if any(page.status != "complete" for page in extraction.pages):
        warnings.append("Some pages need attention: OCR-derived text is review-required, extraction may have failed, or text limits may have been reached.")
    if not extraction.ocr_available and any(page.status == "no_text" for page in extraction.pages):
        warnings.append("Local OCR is unavailable. Install the optional OCR dependencies to process scanned pages.")
    if any(page.status == "ocr_failed" for page in extraction.pages):
        warnings.append("OCR failed on one or more scanned pages; the original remains available for manual review.")
    processing_status = "partial" if warnings else "succeeded"
    activity_id = str(uuid4())
    try:
        with SessionLocal() as session:
            if not session.get(ProjectRow, project_id):
                raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
            session.add(SourceRow(
                id=source_id, project_id=project_id, name=safe_name, media_type="application/pdf", sha256=digest,
                storage_path=str(stored_path), processing_status=processing_status,
                description="User-uploaded PDF; original bytes retained. Extracted page text is derived evidence and is not automatically converted to claims.",
            ))
            for page in extraction.pages:
                session.add(SourcePageArtifactRow(
                    id=str(uuid4()), source_id=source_id, page_number=page.page_number, text=page.text,
                    extraction_status=page.status, extractor_name=page.extractor_name,
                    extractor_version=page.extractor_version,
                    ocr_confidence_mean=page.ocr_confidence_mean,
                ))
            session.add(ActivityRow(id=activity_id, kind="ingest", used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps([source_id])))
            session.commit()
    except Exception:
        stored_path.unlink(missing_ok=True)
        raise

    return {
        "source_id": source_id, "project_id": project_id, "sha256": digest,
        "processing_status": processing_status, "page_count": extraction.page_count,
        "pages_with_text": sum(bool(page.text.strip()) for page in extraction.pages),
        "candidate_claims": 0, "extractor": {"name": extraction.extractor_name, "version": extraction.extractor_version},
        "warnings": warnings, "activity_id": activity_id,
    }


@router.get("/sources/{source_id}/pages")
def list_source_pages(source_id: str) -> list[dict]:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found"})
        _verified_pdf_path(source)
        rows = session.scalars(select(SourcePageArtifactRow).where(SourcePageArtifactRow.source_id == source_id).order_by(SourcePageArtifactRow.page_number)).all()
        return [{
            "source_id": source_id, "page_number": row.page_number,
            "locator": {"kind": "pdf_page", "source_id": source_id, "page_number": row.page_number},
            "extraction_status": row.extraction_status, "character_count": len(row.text),
            "extractor": {"name": row.extractor_name, "version": row.extractor_version},
            "ocr_confidence_mean": row.ocr_confidence_mean,
            "confidence_note": "Uncalibrated mean OCR engine line score; not a probability of correctness." if row.extractor_name == "rapidocr" else None,
            "ocr_confidence_mean": row.ocr_confidence_mean,
            "confidence_note": "Uncalibrated mean OCR engine line score; not a probability of correctness." if row.extractor_name == "rapidocr" else None,
        } for row in rows]


@router.get("/sources/{source_id}/pages/{page_number}")
def get_source_page(source_id: str, page_number: int) -> dict:
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found"})
        _verified_pdf_path(source)
        row = session.scalar(select(SourcePageArtifactRow).where(
            SourcePageArtifactRow.source_id == source_id,
            SourcePageArtifactRow.page_number == page_number,
        ))
        if not row:
            raise HTTPException(404, detail={"code": "SOURCE_PAGE_NOT_FOUND", "message": "Extracted page was not found."})
        return {
            "source_id": source_id, "page_number": page_number,
            "filename": source.name, "sha256": source.sha256,
            "locator": {"kind": "pdf_page", "source_id": source_id, "page_number": page_number},
            "text": row.text, "extraction_status": row.extraction_status,
            "extractor": {"name": row.extractor_name, "version": row.extractor_version},
            "ocr_confidence_mean": row.ocr_confidence_mean,
            "confidence_note": "Uncalibrated mean OCR engine line score; not a probability of correctness." if row.extractor_name == "rapidocr" else None,
            "ocr_confidence_mean": row.ocr_confidence_mean,
            "confidence_note": "Uncalibrated mean OCR engine line score; not a probability of correctness." if row.extractor_name == "rapidocr" else None,
        }


@router.post("/sources/{source_id}/evidence-claims", status_code=201)
def create_pdf_evidence_claim(source_id: str, request: PdfEvidenceClaimIn) -> dict:
    if request.end_offset <= request.start_offset or request.end_offset - request.start_offset != len(request.excerpt):
        raise HTTPException(422, detail={"code": "PDF_LOCATOR_INVALID", "message": "Offsets must be zero-based, end-exclusive, and match the excerpt length."})
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        if source.project_id != request.project_id:
            raise HTTPException(422, detail={"code": "PROJECT_SOURCE_MISMATCH", "message": "PDF source does not belong to the selected project."})
        _verified_pdf_path(source)
        entity = session.get(EntityRow, request.entity_id)
        if not entity or entity.project_id != request.project_id:
            raise HTTPException(422, detail={"code": "ENTITY_PROJECT_MISMATCH", "message": "Entity must belong to the selected project."})
        page = session.scalar(select(SourcePageArtifactRow).where(
            SourcePageArtifactRow.source_id == source_id,
            SourcePageArtifactRow.page_number == request.page_number,
        ))
        if not page:
            raise HTTPException(422, detail={"code": "PDF_PAGE_INVALID", "message": "The requested extracted PDF page does not exist."})
        if page.extraction_status not in {"complete", "ocr_review_required"}:
            raise HTTPException(422, detail={"code": "PDF_PAGE_TEXT_UNAVAILABLE", "message": "This page does not have usable text for claim authoring."})
        if request.end_offset > len(page.text) or page.text[request.start_offset:request.end_offset] != request.excerpt:
            raise HTTPException(422, detail={"code": "PDF_LOCATOR_MISMATCH", "message": "The excerpt does not match the stored page text at the supplied offsets."})
        claim_id = str(uuid4())
        locator = {
            "kind": "pdf_text_span", "source_id": source.id, "source_filename": source.name,
            "source_sha256": source.sha256, "page_number": page.page_number,
            "quote": request.excerpt, "start_offset": request.start_offset,
            "end_offset": request.end_offset, "offset_convention": "zero_based_end_exclusive",
            "extraction_method": page.extractor_name, "extraction_version": page.extractor_version,
            "locator_status": "verified", "display": f"Page {page.page_number}",
        }
        conditions = _parse_operating_conditions(request.operating_conditions)
        if conditions:
            locator["operating_conditions"] = conditions
        session.add(ClaimRow(
            id=claim_id, project_id=request.project_id, entity_id=entity.id, source_id=source.id,
            predicate_id=request.predicate_id, value_raw=request.value, unit_raw=request.unit or None,
            valid_time=request.timestamp or None, locator_kind="pdf_text_span",
            locator_json=json.dumps(locator, ensure_ascii=False), claim_origin="human_authored", review_status="pending",
        ))
        activity_id = str(uuid4())
        session.add(ActivityRow(id=activity_id, kind="create_claim", used_ids_json=json.dumps([source.id, entity.id]), generated_ids_json=json.dumps([claim_id])))
        session.commit()
        return {"id": claim_id, "project_id": request.project_id, "entity_id": entity.id,
                "source_id": source.id, "predicate_id": request.predicate_id, "value_raw": request.value,
                "unit_raw": request.unit, "valid_time": request.timestamp, "locator_kind": "pdf_text_span",
                "locator_json": json.dumps(locator, ensure_ascii=False), "claim_origin": "human_authored",
                "review_status": "pending", "activity_id": activity_id}


@router.get("/ontology")
def ontology() -> dict:
    return {"version": "industrial-profile-v0.1", "entity_types": [{"id": "industrial:Equipment", "label": "Equipment"}, {"id": "industrial:Sensor", "label": "Sensor"}], "predicates": [{"id": "industrial:temperature", "label": "Temperature", "quantity_kind": "temperature"}], "relationships": [{"id": "industrial:PART_OF", "label": "Part of"}, {"id": "industrial:LOCATED_AT", "label": "Located at"}], "note": "Minimal demo vocabulary; no graph mutation or ontology editor is enabled."}


@router.post("/projects/{project_id}/sources/upload-image", status_code=201)
async def upload_image(project_id: str, file: UploadFile = File(...)) -> dict:
    allowed = {"image/png", "image/jpeg", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Upload a PNG, JPEG, or WebP image."})
    content = await file.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "Image files are limited to 10 MiB."})
    valid_signature = (
        (file.content_type == "image/png" and content.startswith(b"\x89PNG\r\n\x1a\n"))
        or (file.content_type == "image/jpeg" and content.startswith(b"\xff\xd8\xff"))
        or (file.content_type == "image/webp" and len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP")
    )
    if not valid_signature:
        raise HTTPException(422, detail={"code": "IMAGE_INVALID", "message": "Image content does not match PNG, JPEG, or WebP format."})
    source_id = str(uuid4())
    digest = hashlib.sha256(content).hexdigest()
    extension = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}[file.content_type]
    name = Path(file.filename or f"drawing.{extension}").name
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    path = (SOURCE_DIR / f"{source_id}.{extension}").resolve()
    path.write_bytes(content)
    try:
        with SessionLocal() as session:
            if not session.get(ProjectRow, project_id):
                raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
            session.add(SourceRow(id=source_id, project_id=project_id, name=name, media_type=file.content_type, sha256=digest, storage_path=str(path), processing_status="succeeded", description="Original image retained; AI processing requires explicit user action."))
            session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"source_id": source_id, "project_id": project_id, "sha256": digest, "processing_status": "stored", "ai_processing": "requires_explicit_action"}


@router.post("/sources/{source_id}/ai-extract", status_code=201)
async def ai_extract_source(source_id: str, external_processing_confirmed: bool = False) -> dict:
    if not external_processing_confirmed:
        raise HTTPException(400, detail={"code": "EXTERNAL_PROCESSING_CONFIRMATION_REQUIRED", "message": "Confirm that this source may be sent to the configured external AI provider."})
    with SessionLocal() as session:
        source = session.get(SourceRow, source_id)
        if not source:
            raise HTTPException(404, detail={"code": "SOURCE_NOT_FOUND", "message": "Source not found."})
        if source.media_type != "application/pdf" and not source.media_type.startswith("image/"):
            raise HTTPException(415, detail={"code": "AI_SOURCE_UNSUPPORTED", "message": "AI extraction supports PDF and image sources only."})
        if not source.storage_path:
            raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original source content is unavailable."})
        path = Path(source.storage_path).resolve()
        if SOURCE_DIR not in path.parents or not path.is_file():
            raise HTTPException(404, detail={"code": "SOURCE_CONTENT_UNAVAILABLE", "message": "Original source content is unavailable."})
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != source.sha256:
            raise HTTPException(409, detail={"code": "SOURCE_HASH_MISMATCH", "message": "Stored source bytes do not match the registered SHA-256."})
        if len(content) > (MAX_PDF_BYTES if source.media_type == "application/pdf" else MAX_IMAGE_BYTES):
            raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "message": "Source exceeds the AI processing size limit."})
        project_id, mime_type, source_name, source_hash = source.project_id, source.media_type, source.name, source.sha256
        prior = session.scalars(select(ActivityRow).where(ActivityRow.kind == "ai_extract")).all()
        if any(source_id in json.loads(row.used_ids_json) for row in prior):
            raise HTTPException(409, detail={"code": "AI_ALREADY_PROCESSED", "message": "This source has already been processed; duplicate processing is blocked."})

    try:
        result, provider_name, model_name = await run_in_threadpool(ai_extract, content, mime_type)
    except ProviderError as exc:
        status = 503 if exc.code in {"AI_NOT_CONFIGURED", "PROVIDER_UNAVAILABLE"} else (504 if exc.code == "PROVIDER_TIMEOUT" else (429 if exc.code == "PROVIDER_RATE_LIMITED" else 502))
        raise HTTPException(status, detail={"code": exc.code, "message": str(exc)}) from exc

    observed_at = datetime.now(timezone.utc).isoformat()
    created = []
    with SessionLocal() as session:
        entities = session.scalars(select(EntityRow).where(EntityRow.project_id == project_id)).all()
        by_identifier = {entity.identifier.casefold(): entity.id for entity in entities}
        for number, observation in enumerate(result.observations):
            entity_id = by_identifier.get(observation.entity_identifier.casefold()) if observation.entity_identifier else None
            page = observation.page_number
            locator = {"kind": "ai_observation", "source_id": source_id, "source_sha256": source_hash,
                       "filename": source_name, "page_number": page, "supporting_text": observation.supporting_text,
                       "quote": observation.supporting_text,
                       "provider": provider_name, "model": model_name, "processed_at": observed_at,
                       "confidence": observation.confidence, "uncertainty": observation.uncertainty,
                       "operating_conditions": observation.operating_conditions, "observation_index": number,
                       "locator_status": "unverified"}
            claim_id = str(uuid4())
            session.add(ClaimRow(id=claim_id, project_id=project_id, entity_id=entity_id, source_id=source_id,
                                 predicate_id=observation.property, value_raw=observation.value,
                                 unit_raw=observation.unit, valid_time=observation.timestamp,
                                 locator_kind="ai_observation", locator_json=json.dumps(locator),
                                 claim_origin="ai_generated", review_status="pending"))
            created.append(claim_id)
        session.add(ActivityRow(id=str(uuid4()), kind="ai_extract", used_ids_json=json.dumps([source_id]), generated_ids_json=json.dumps(created)))
        session.commit()
    return {"source_id": source_id, "source_sha256": source_hash, "filename": source_name,
            "processing_status": "succeeded", "provider": provider_name, "model": model_name,
            "processed_at": observed_at, "candidate_claim_ids": created,
            "candidate_count": len(created), "review_status": "pending", "external_processing": True}
