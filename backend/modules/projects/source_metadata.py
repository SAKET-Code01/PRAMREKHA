from pathlib import Path
import os

from sqlalchemy import func, select

from backend.infrastructure.persistence.models import SourcePageArtifactRow, SourceRow


SOURCE_DIR = Path(os.getenv("PRAMREKHA_SOURCE_DIR", "data/source-files")).resolve()


def source_capabilities(session, source: SourceRow) -> dict:
    available = False
    if source.storage_path:
        path = Path(source.storage_path).resolve()
        available = SOURCE_DIR in path.parents and path.is_file()
    is_pdf = source.media_type == "application/pdf"
    if is_pdf:
        artifact_count = session.scalar(select(func.count()).select_from(SourcePageArtifactRow).where(SourcePageArtifactRow.source_id == source.id)) or 0
        page_count = artifact_count or None
        pages_with_text = session.scalar(select(func.count()).select_from(SourcePageArtifactRow).where(
            SourcePageArtifactRow.source_id == source.id,
            SourcePageArtifactRow.extraction_status.in_(["complete", "truncated", "ocr_review_required"]),
        )) if artifact_count else None
    else:
        page_count = None
        pages_with_text = None
    origin = "synthetic_fixture" if source.description.startswith("Synthetic") else ("user_uploaded" if source.storage_path else "unknown")
    return {
        "content_available": available, "page_count": page_count,
        "pages_with_text": pages_with_text, "data_origin": origin,
    }


def source_list_item(session, source: SourceRow) -> dict:
    return {
        "id": source.id, "project_id": source.project_id, "name": source.name,
        "media_type": source.media_type, "sha256": source.sha256,
        "processing_status": source.processing_status, "description": source.description,
        **source_capabilities(session, source),
    }
