import hashlib
import io
import json

from docx import Document

from backend.modules.projects.api import MAX_DOCX_BYTES


DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def create_project(client):
    project = client.post("/api/v1/projects", json={"name": "DOCX evidence test"})
    assert project.status_code == 201
    project_id = project.json()["id"]
    entity = client.post("/api/v1/entities", json={"project_id": project_id, "type_id": "industrial:Equipment", "label": "Pump 101", "identifier": "P-101"})
    assert entity.status_code == 201
    return project_id, entity.json()["id"]


def docx_bytes():
    document = Document()
    document.add_heading("Inspection report", level=1)
    document.add_paragraph("Synthetic inspection evidence: bearing temperature was recorded as 84 degC.")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Equipment"
    table.cell(0, 1).text = "Reading"
    table.cell(1, 0).text = "P-101"
    table.cell(1, 1).text = "84 degC"
    stream = io.BytesIO()
    document.save(stream)
    return stream.getvalue()


def upload_docx(client, project_id, content, filename="inspection.docx"):
    return client.post(f"/api/v1/projects/{project_id}/sources/upload-docx", files={"file": (filename, content, DOCX_TYPE)})


def test_docx_upload_preview_claim_provenance_and_pending_review(client):
    project_id, entity_id = create_project(client)
    content = docx_bytes()
    uploaded = upload_docx(client, project_id, content)
    assert uploaded.status_code == 201, uploaded.text
    source = uploaded.json()
    assert source["sha256"] == hashlib.sha256(content).hexdigest()
    assert source["block_count"] == 6
    preview_response = client.get(f"/api/v1/sources/{source['source_id']}/docx-preview")
    assert preview_response.status_code == 200
    preview = preview_response.json()
    assert preview["sha256"] == source["sha256"]
    paragraph = next(block for block in preview["blocks"] if "84 degC" in block["text"])
    cell = next(block for block in preview["blocks"] if block["text"] == "P-101")
    assert paragraph["kind"] == "paragraph"
    assert paragraph["style"] == "Normal"
    assert cell["kind"] == "table_cell"
    assert cell["locator"]["table_index"] == 0
    created = client.post(f"/api/v1/sources/{source['source_id']}/docx-claims", json={"entity_id": entity_id, "predicate_id": "industrial:bearing-temperature", "value": "84", "unit": "degC", "timestamp": "2026-12-09T10:00:00+05:30", "locator": paragraph["locator"], "excerpt": paragraph["text"]})
    assert created.status_code == 201, created.text
    claim = client.get("/api/v1/claims", params={"project_id": project_id}).json()[0]
    locator = json.loads(claim["locator_json"])
    assert claim["review_status"] == "pending"
    assert claim["source_id"] == source["source_id"]
    assert locator["source_sha256"] == source["sha256"]
    assert locator["paragraph_index"] == paragraph["locator"]["paragraph_index"]
    assert locator["quote"] == paragraph["text"]
    invalid = client.post(f"/api/v1/sources/{source['source_id']}/docx-claims", json={"entity_id": entity_id, "predicate_id": "industrial:bearing-temperature", "value": "1", "locator": paragraph["locator"], "excerpt": "tampered"})
    assert invalid.status_code == 422


def test_docx_rejects_malformed_unsupported_and_oversized_uploads(client):
    project_id, _ = create_project(client)
    malformed = upload_docx(client, project_id, b"not a Word package")
    assert malformed.status_code == 422
    unsupported = upload_docx(client, project_id, b"ignored", "report.docm")
    assert unsupported.status_code == 415
    oversized = upload_docx(client, project_id, b"x" * (MAX_DOCX_BYTES + 1))
    assert oversized.status_code == 413
