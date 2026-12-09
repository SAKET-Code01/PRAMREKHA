import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.infrastructure.persistence.models import ClaimRow, EntityRow, ProjectRow, SourceRow

PROJECT_ID = "pramrekha-demo-project"
ENTITY_ID = "pump-p102"


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def seed_demo(session: Session) -> None:
    if session.scalar(select(ProjectRow.id).where(ProjectRow.id == PROJECT_ID)):
        return
    session.add(ProjectRow(
        id=PROJECT_ID,
        name="HV-2041 commissioning review",
        description="Synthetic example case. Values are illustrative and are not operational data.",
    ))
    sources = [
        SourceRow(id="source-maintenance", project_id=PROJECT_ID, name="maintenance-log.csv", media_type="text/csv", sha256=_hash("synthetic-maintenance-log-v1"), processing_status="succeeded", description="Synthetic maintenance observation"),
        SourceRow(id="source-sensor", project_id=PROJECT_ID, name="temperature-sensor.csv", media_type="text/csv", sha256=_hash("synthetic-sensor-log-v1"), processing_status="succeeded", description="Synthetic sensor observation"),
        SourceRow(id="source-report", project_id=PROJECT_ID, name="commissioning-report.pdf", media_type="application/pdf", sha256=_hash("synthetic-commissioning-report-v1"), processing_status="succeeded", description="Synthetic commissioning excerpt"),
    ]
    entity = EntityRow(id=ENTITY_ID, project_id=PROJECT_ID, type_id="industrial:Equipment", label="Pump P-102", identifier="P-102", description="Synthetic hot-water circulation pump")
    session.add_all([*sources, entity])
    observations = [
        ("claim-maintenance", "source-maintenance", "87", "°C", "CSV row 2"),
        ("claim-sensor", "source-sensor", "188.6", "°F", "CSV row 2"),
        ("claim-report", "source-report", "94", "°C", "Page 2, paragraph 1"),
    ]
    for claim_id, source_id, value, unit, locator in observations:
        kind = "csv_cell" if source_id != "source-report" else "pdf_text"
        location = {"kind": kind, "display": locator, "row_index": 2 if kind == "csv_cell" else None, "page_number": 2 if kind == "pdf_text" else None, "quote": f"Temperature recorded as {value} {unit}"}
        session.add(ClaimRow(
            id=claim_id, project_id=PROJECT_ID, entity_id=ENTITY_ID, source_id=source_id,
            predicate_id="industrial:temperature", value_raw=value, unit_raw=unit,
            valid_time="2026-12-07T10:00:00+05:30", locator_kind=kind,
            locator_json=json.dumps(location), claim_origin="extracted", review_status="confirmed",
        ))
    session.commit()
