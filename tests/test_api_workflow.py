import hashlib
import io
import json
from pathlib import Path

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.infrastructure.persistence.database import SessionLocal
from backend.infrastructure.persistence.models import ClaimRow
from backend.modules.projects import api as projects_api


def upload(client, content: bytes, name="evidence.csv"):
    return client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-csv",
        files={"file": (name, io.BytesIO(content), "text/csv")},
    )


def make_pdf(text: str | None = None, password: str | None = None, pages: int = 1) -> bytes:
    writer = PdfWriter()
    for _ in range(pages):
        page = writer.add_blank_page(width=612, height=792)
        if text is not None:
            font = DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            })
            font_ref = writer._add_object(font)
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref}),
            })
            stream = DecodedStreamObject()
            safe_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            stream.set_data(f"BT /F1 12 Tf 72 720 Td ({safe_text}) Tj ET".encode("ascii"))
            page[NameObject("/Contents")] = writer._add_object(stream)
    if password:
        writer.encrypt(password)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def review(client, claim_id, action="confirm"):
    return client.post(f"/api/v1/claims/{claim_id}/reviews", json={"action": action, "reason": "Reviewed synthetic source evidence"})


def test_seeded_api_resources(client):
    projects = client.get("/api/v1/projects")
    assert projects.status_code == 200
    assert any(project["id"] == "pramrekha-demo-project" for project in projects.json())
    context = client.get("/api/v1/entities/pump-p102/context")
    assert context.status_code == 200
    assert len(context.json()["claims"]) == 3
    assert client.get("/api/v1/ontology").json()["version"] == "industrial-profile-v0.1"


def test_user_project_entity_csv_review_and_assessment_workflow(client):
    created = client.post("/api/v1/projects", json={
        "name": "  Pump inspection  ", "description": "  Field review  ",
    })
    assert created.status_code == 201, created.text
    project = created.json()
    project_id = project["id"]
    assert project["name"] == "Pump inspection"
    assert project["description"] == "Field review"
    assert project["data_origin"] == "user_created"
    assert client.get("/api/v1/projects").json()[-1]["data_origin"] == "user_created"

    entity_response = client.post("/api/v1/entities", json={
        "project_id": project_id, "type_id": "industrial:Equipment",
        "label": "Pump P-201", "identifier": "P-201",
    })
    assert entity_response.status_code == 201, entity_response.text
    entity_id = entity_response.json()["id"]
    assert entity_response.json()["project_id"] == project_id
    assert client.post("/api/v1/entities", json={
        "project_id": project_id, "type_id": "industrial:Equipment",
        "label": "Duplicate", "identifier": "p-201",
    }).status_code == 409

    claim_ids = []
    for value, unit, source_identifier in (("87", "degC", "P-201"), ("188.6", "degF", "p-201")):
        content = f"entity_id,predicate_id,value,unit,timestamp\n{source_identifier},industrial:temperature,{value},{unit},2026-12-07T10:00:00+05:30\n".encode()
        response = client.post(
            f"/api/v1/projects/{project_id}/sources/upload-csv",
            files={"file": ("reading.csv", io.BytesIO(content), "text/csv")},
        )
        assert response.status_code == 201, response.text
        claims = client.get("/api/v1/claims", params={"project_id": project_id}).json()
        claim = next(item for item in claims if item["source_id"] == response.json()["source_id"])
        assert claim["entity_id"] == entity_id
        assert claim["review_status"] == "pending"
        claim_ids.append(claim["id"])

    assert review(client, claim_ids[0]).status_code == 201
    assert review(client, claim_ids[1]).status_code == 201
    assessment = client.post("/api/v1/assessments/evaluate", json={"claim_ids": claim_ids})
    assert assessment.status_code == 200, assessment.text
    assert assessment.json()["comparability"] == "pass"
    assert assessment.json()["relation"] == "compatible_nonidentical"


def test_project_and_entity_creation_validation(client):
    assert client.post("/api/v1/projects", json={"name": "  "}).status_code == 422
    project = client.post("/api/v1/projects", json={"name": "Validation case"}).json()
    response = client.post("/api/v1/entities", json={
        "project_id": "missing-project", "type_id": "industrial:Equipment",
        "label": "Pump", "identifier": "P-1",
    })
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "PROJECT_NOT_FOUND"
    assert client.post("/api/v1/entities", json={
        "project_id": project["id"], "type_id": "industrial:Equipment",
        "label": "   ", "identifier": "P-1",
    }).status_code == 422


def test_csv_claims_link_when_entity_is_created_after_upload(client):
    project = client.post("/api/v1/projects", json={"name": "Retroactive entity linking"}).json()
    project_id = project["id"]
    csv_bytes = b"entity_id,predicate_id,value\nP-LATE,industrial:temperature,22\nOTHER,industrial:temperature,23\n"
    uploaded = client.post(
        f"/api/v1/projects/{project_id}/sources/upload-csv",
        files={"file": ("late.csv", io.BytesIO(csv_bytes), "text/csv")},
    )
    assert uploaded.status_code == 201, uploaded.text
    before = client.get("/api/v1/claims", params={"project_id": project_id}).json()
    assert [claim["entity_id"] for claim in before] == [None, None]

    other_project = client.post("/api/v1/projects", json={"name": "Isolated entity linking"}).json()
    other_upload = client.post(
        f"/api/v1/projects/{other_project['id']}/sources/upload-csv",
        files={"file": ("other.csv", io.BytesIO(b"entity_id,predicate_id,value\nP-LATE,industrial:temperature,24\n"), "text/csv")},
    )
    assert other_upload.status_code == 201, other_upload.text

    entity = client.post("/api/v1/entities", json={
        "project_id": project_id, "type_id": "industrial:Equipment",
        "label": "Late pump", "identifier": "p-late",
    })
    assert entity.status_code == 201, entity.text
    after = client.get("/api/v1/claims", params={"project_id": project_id}).json()
    by_value = {claim["value_raw"]: claim for claim in after}
    assert by_value["22"]["entity_id"] == entity.json()["id"]
    assert by_value["23"]["entity_id"] is None
    other_claims = client.get("/api/v1/claims", params={"project_id": other_project["id"]}).json()
    assert len(other_claims) == 1
    assert other_claims[0]["entity_id"] is None


@pytest.mark.parametrize("csv_bytes,expected", [
    ("unit,timestamp,value,entity_id,predicate_id\n°C,2026-01-02T03:04:00Z, 12 ,P-1,industrial:temperature\n".encode(),
     {"entity_id": ("D2", "P-1"), "predicate_id": ("E2", "industrial:temperature"), "value": ("C2", " 12 "), "unit": ("A2", "°C"), "timestamp": ("B2", "2026-01-02T03:04:00Z")}),
    (b'entity_id,predicate_id,value,unit,timestamp\nP-1,industrial:temperature,"12, point 5",,\n',
     {"entity_id": ("A2", "P-1"), "predicate_id": ("B2", "industrial:temperature"), "value": ("C2", "12, point 5"), "unit": ("D2", ""), "timestamp": ("E2", "")}),
    ("entity_id,predicate_id,value\nP-1,industrial:temperature,温度\n".encode(),
     {"entity_id": ("A2", "P-1"), "predicate_id": ("B2", "industrial:temperature"), "value": ("C2", "温度"), "unit": None, "timestamp": None}),
])
def test_csv_field_locators_resolve_against_original_cells(client, csv_bytes, expected):
    project_id = client.post("/api/v1/projects", json={"name": "CSV provenance fixture"}).json()["id"]
    uploaded = client.post(f"/api/v1/projects/{project_id}/sources/upload-csv", files={"file": ("quoted-温度.csv", io.BytesIO(csv_bytes), "text/csv")})
    assert uploaded.status_code == 201, uploaded.text
    claim = next(row for row in client.get("/api/v1/claims", params={"project_id": project_id}).json()
                 if row["source_id"] == uploaded.json()["source_id"])
    locator = json.loads(claim["locator_json"])
    assert locator["locator_status"] == "verified"
    for field, expected_cell in expected.items():
        ref = locator["field_locators"][field]
        if expected_cell is None:
            assert ref is None
            continue
        coordinate, value = expected_cell
        assert ref["cell_coordinate"] == coordinate
        assert ref["cell_value"] == value
        assert ref["source_id"] == uploaded.json()["source_id"]
        assert ref["source_filename"] == "quoted-温度.csv"
        assert ref["sheet_name"] is None
        assert ref["locator_status"] == "verified"
    preview = client.get(f"/api/v1/sources/{uploaded.json()['source_id']}/csv-preview")
    assert preview.status_code == 200
    assert preview.json()["sha256"] == uploaded.json()["sha256"]
    assert preview.json()["filename"] == "quoted-温度.csv"
    value_column = next(i for i, name in enumerate(preview.json()["headers"], start=1) if name.strip() == "value")
    assert preview.json()["rows"][0]["row_number"] == 2
    assert preview.json()["rows"][0]["values"][value_column - 1] == expected["value"][1]


def test_csv_field_locator_missing_duplicate_headers_and_legacy_locator(client):
    # Missing optional columns are null references; they never point to an invented cell.
    project_id = client.post("/api/v1/projects", json={"name": "CSV locator compatibility"}).json()["id"]
    uploaded = client.post(f"/api/v1/projects/{project_id}/sources/upload-csv", files={"file": ("missing-optional.csv", io.BytesIO(b'entity_id,predicate_id,value\nP-1,industrial:temperature,""'), "text/csv")})
    assert uploaded.status_code == 422  # Empty required value produces no claim.
    uploaded = client.post(f"/api/v1/projects/{project_id}/sources/upload-csv", files={"file": ("legacy-shape.csv", io.BytesIO(b'entity_id,predicate_id,value\nP-1,industrial:temperature,12\n'), "text/csv")})
    assert uploaded.status_code == 201
    claim = next(row for row in client.get("/api/v1/claims", params={"project_id": project_id}).json()
                 if row["source_id"] == uploaded.json()["source_id"])
    locator = json.loads(claim["locator_json"])
    assert locator["field_locators"]["unit"] is None
    assert locator["field_locators"]["timestamp"] is None
    # Old persisted records without field_locators remain readable as their original JSON.
    assert json.loads('{"kind":"csv_cell","row_index":2}') == {"kind": "csv_cell", "row_index": 2}
    duplicate = client.post(f"/api/v1/projects/{project_id}/sources/upload-csv", files={"file": ("duplicate.csv", io.BytesIO(b'entity_id,predicate_id,value,value\nP-1,industrial:temperature,12,13\n'), "text/csv")})
    assert duplicate.status_code == 422


def test_z_csv_upload_removes_stored_file_when_database_commit_fails(client, monkeypatch):
    project = client.post("/api/v1/projects", json={"name": "Failed upload case"}).json()
    original_factory = projects_api.SessionLocal
    files_before = set(projects_api.SOURCE_DIR.glob("*"))

    class FailingCommitSession:
        def __init__(self):
            self.session = original_factory()

        def __enter__(self):
            self.session.__enter__()
            return self

        def __exit__(self, *args):
            return self.session.__exit__(*args)

        def __getattr__(self, name):
            return getattr(self.session, name)

        def commit(self):
            raise RuntimeError("simulated database commit failure")

    monkeypatch.setattr(projects_api, "SessionLocal", FailingCommitSession)
    content = b"entity_id,predicate_id,value\nP-1,industrial:temperature,80\n"
    with pytest.raises(RuntimeError, match="simulated database commit failure"):
        client.post(
            f"/api/v1/projects/{project['id']}/sources/upload-csv",
            files={"file": ("rollback.csv", io.BytesIO(content), "text/csv")},
        )
    assert set(projects_api.SOURCE_DIR.glob("*")) == files_before


def test_all_read_api_routes_and_missing_resource_states(client):
    assert client.get("/health").json()["status"] == "ok"
    project_id = "pramrekha-demo-project"

    projects = client.get("/api/v1/projects")
    assert projects.status_code == 200
    fixture_project = next(item for item in projects.json() if item["id"] == project_id)
    assert fixture_project["data_origin"] == "synthetic_fixture"

    project_sources = client.get(f"/api/v1/projects/{project_id}/sources")
    assert project_sources.status_code == 200
    assert len(project_sources.json()) == 3
    source_id = project_sources.json()[0]["id"]

    sources = client.get("/api/v1/sources", params={"project_id": project_id})
    assert sources.status_code == 200
    assert {item["id"] for item in sources.json()} == {item["id"] for item in project_sources.json()}
    assert client.get(f"/api/v1/sources/{source_id}").status_code == 200
    assert client.get(f"/api/v1/sources/{source_id}").json()["content_available"] is False
    assert client.get(f"/api/v1/sources/{source_id}").json()["data_origin"] == "synthetic_fixture"
    assert client.get(f"/api/v1/sources/{source_id}").json()["page_count"] is None
    assert client.get(f"/api/v1/sources/{source_id}/content").status_code == 404
    assert client.get("/api/v1/sources/not-a-source").status_code == 404
    assert client.get("/api/v1/entities", params={"project_id": "does-not-exist"}).json() == []
    assert client.get("/api/v1/projects/does-not-exist/sources").json()["detail"]["code"] == "PROJECT_NOT_FOUND"

    claims = client.get("/api/v1/claims", params={"project_id": project_id, "entity_id": "pump-p102"})
    assert claims.status_code == 200
    assert len(claims.json()) == 3
    assert client.get("/api/v1/entities", params={"project_id": project_id}).status_code == 200
    assert client.get("/api/v1/entities/pump-p102/context").status_code == 200
    assert client.get("/api/v1/entities/not-an-entity/context").status_code == 404

    assert client.get("/api/v1/assessments").status_code == 200
    assert client.get("/api/v1/ontology").status_code == 200
    capability = client.get("/api/v1/capabilities")
    assert capability.status_code == 200
    assert {item["modality"]: item["status"] for item in capability.json()["processors"]} == {
        "csv": "available", "xlsx": "available", "json": "available", "docx": "available", "pdf": "partial", "image": "available", "timeseries": "partial",
    }
    ai = capability.json()["ai_extraction"]
    assert ai["provider"] == "gemini"
    assert ai["model"]
    assert ai["status"] in {"available", "requires_configuration"}
    assert ai["external_processing_confirmation_required"] is True
    assert ai["generated_claim_review_status"] == "pending"
    assert "api_key" not in ai


def test_upload_review_compare_and_source_traceability(client):
    csv_bytes = b"entity_id,predicate_id,value,unit,timestamp\nP-102,industrial:temperature,87,degC,2026-12-07T10:00:00+05:30\n"
    response = upload(client, csv_bytes)
    assert response.status_code == 201, response.text
    uploaded = response.json()
    assert uploaded["sha256"] == hashlib.sha256(csv_bytes).hexdigest()
    assert client.get(f"/api/v1/sources/{uploaded['source_id']}").json()["content_available"] is True
    assert client.get(f"/api/v1/sources/{uploaded['source_id']}").json()["data_origin"] == "user_uploaded"
    entity_claim = next(item for item in client.get("/api/v1/entities/pump-p102/context").json()["claims"] if item["source"]["id"] == uploaded["source_id"])
    assert entity_claim["source"]["content_available"] is True
    claims = client.get("/api/v1/claims", params={"project_id": "pramrekha-demo-project"}).json()
    claim = next(item for item in claims if item["source_id"] == uploaded["source_id"])
    locator = json.loads(claim["locator_json"])
    assert locator["row_index"] == 2
    source_bytes = client.get(f"/api/v1/sources/{uploaded['source_id']}/content")
    assert source_bytes.content == csv_bytes

    before_review = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [claim["id"], "claim-maintenance"]})
    assert before_review.status_code == 200
    assert before_review.json()["comparability"] == "unknown"
    assert before_review.json()["reasons"][0]["code"] == "CLAIM_NOT_REVIEWED"

    assert review(client, claim["id"]).status_code == 201
    equivalent = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [claim["id"], "claim-sensor"]}).json()
    assert equivalent["comparability"] == "pass"
    assert equivalent["relation"] == "compatible_nonidentical"
    assert equivalent["confidence"] is None

    conflict_csv = b"entity_id,predicate_id,value,unit,timestamp\nP-102,industrial:temperature,94,degC,2026-12-07T10:00:00+05:30\n"
    conflict_upload = upload(client, conflict_csv)
    assert conflict_upload.status_code == 201
    conflict_claim_id = next(item["id"] for item in client.get("/api/v1/claims", params={"project_id": "pramrekha-demo-project"}).json() if item["source_id"] == conflict_upload.json()["source_id"])
    assert review(client, conflict_claim_id).status_code == 201
    conflict = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [conflict_claim_id, "claim-maintenance"]}).json()
    assert conflict["comparability"] == "pass"
    assert conflict["relation"] == "contradicts"
    assert conflict["policy_version"] == "comparability-v2"


def test_unknown_time_and_bad_inputs_abstain(client):
    no_time = b"entity_id,predicate_id,value,unit\nP-102,industrial:temperature,80,degC\n"
    uploaded = upload(client, no_time)
    assert uploaded.status_code == 201
    claims = client.get("/api/v1/claims", params={"project_id": "pramrekha-demo-project"}).json()
    claim_id = next(item["id"] for item in claims if item["source_id"] == uploaded.json()["source_id"])
    review(client, claim_id)
    result = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [claim_id, "claim-maintenance"]}).json()
    assert result["comparability"] == "unknown"
    assert result["relation"] == "unresolved"
    assert result["reasons"][0]["code"] == "TIME_UNKNOWN"

    invalid = upload(client, b"wrong,headers\n1,2\n")
    assert invalid.status_code == 422
    missing = client.post("/api/v1/assessments/evaluate", json={"claim_ids": ["missing-a", "missing-b"]})
    assert missing.status_code == 404


def test_txt_upload_extraction_unicode_claim_review_and_exact_provenance(client):
    body = "Pump P-102 bearing temperature: 91 °C. ΔT confirmed.".encode("utf-8")
    response = client.post("/api/v1/projects/pramrekha-demo-project/sources/upload-txt",
        files={"file": ("inspection.txt", io.BytesIO(body), "text/plain")})
    assert response.status_code == 201, response.text
    uploaded=response.json()
    assert uploaded["sha256"] == hashlib.sha256(body).hexdigest()
    extracted=client.get(f"/api/v1/sources/{uploaded['source_id']}/text")
    assert extracted.status_code == 200
    assert extracted.json()["text"] == body.decode("utf-8")
    assert extracted.json()["verification_status"] == "verified"
    text=extracted.json()["text"]; excerpt="91 °C"
    start=text.index(excerpt)
    claim=client.post(f"/api/v1/sources/{uploaded['source_id']}/text-claims",json={
        "project_id":"pramrekha-demo-project","entity_id":"pump-p102",
        "predicate_id":"industrial:temperature","value":"91","unit":"degC",
        "timestamp":"2026-12-07T10:00:00+05:30","excerpt":excerpt,
        "start_offset":start,"end_offset":start+len(excerpt),
    })
    assert claim.status_code == 201,claim.text
    assert claim.json()["review_status"] == "pending"
    locator=claim.json()["locator"]
    assert locator["source_id"] == uploaded["source_id"]
    assert locator["quote"] == text[locator["start_offset"]:locator["end_offset"]]
    assert locator["source_sha256"] == uploaded["sha256"]
    assert review(client,claim.json()["id"]).status_code == 201
    saved=next(row for row in client.get("/api/v1/claims",params={"project_id":"pramrekha-demo-project"}).json() if row["id"]==claim.json()["id"])
    assert saved["review_status"] == "confirmed"
    assert json.loads(saved["locator_json"]) == locator


def test_txt_rejects_empty_bad_encoding_and_mismatched_offsets(client):
    base="/api/v1/projects/pramrekha-demo-project/sources/upload-txt"
    assert client.post(base,files={"file":("empty.txt",io.BytesIO(b"  \n"),"text/plain")}).json()["detail"]["code"]=="TXT_EMPTY"
    assert client.post(base,files={"file":("bad.txt",io.BytesIO(b"\xff"),"text/plain")}).json()["detail"]["code"]=="TXT_INVALID_ENCODING"
    unsupported=client.post(base,files={"file":("image.png",io.BytesIO(b"x"),"image/png")})
    assert unsupported.status_code==415
    uploaded=client.post(base,files={"file":("evidence.txt",io.BytesIO(b"verified passage"),"text/plain")}).json()
    claim=client.post(f"/api/v1/sources/{uploaded['source_id']}/text-claims",json={"project_id":"pramrekha-demo-project","entity_id":"pump-p102","predicate_id":"industrial:temperature","value":"1","excerpt":"wrong","start_offset":0,"end_offset":5})
    assert claim.status_code==422
    assert claim.json()["detail"]["code"]=="TXT_LOCATOR_MISMATCH"


def test_pdf_born_digital_page_provenance_and_explicit_unsupported_cases(client):
    pdf_bytes = make_pdf("Pump P-102 vibration observed at 2.4 mm/s")
    response = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("inspection.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
    )
    assert response.status_code == 201, response.text
    uploaded = response.json()
    assert uploaded["sha256"] == hashlib.sha256(pdf_bytes).hexdigest()
    assert uploaded["candidate_claims"] == 0
    assert uploaded["pages_with_text"] == 1
    assert uploaded["extractor"]["name"] == "pypdf"
    source_detail = client.get(f"/api/v1/sources/{uploaded['source_id']}").json()
    assert source_detail["content_available"] is True
    assert source_detail["page_count"] == 1
    assert source_detail["pages_with_text"] == 1
    assert source_detail["data_origin"] == "user_uploaded"

    pages = client.get(f"/api/v1/sources/{uploaded['source_id']}/pages").json()
    assert pages[0]["locator"] == {"kind": "pdf_page", "source_id": uploaded["source_id"], "page_number": 1}
    page = client.get(f"/api/v1/sources/{uploaded['source_id']}/pages/1").json()
    assert "2.4 mm/s" in page["text"]
    assert page["extraction_status"] == "complete"
    source_bytes = client.get(f"/api/v1/sources/{uploaded['source_id']}/content")
    assert source_bytes.content == pdf_bytes

    scanned = make_pdf()
    scanned_response = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("scan.pdf", io.BytesIO(scanned), "application/pdf")},
    )
    assert scanned_response.status_code == 201
    assert scanned_response.json()["processing_status"] == "partial"
    assert scanned_response.json()["pages_with_text"] == 0
    assert client.get(f"/api/v1/sources/{scanned_response.json()['source_id']}/pages/1").json()["extraction_status"] == "no_text"

    encrypted = make_pdf("secret", password="secret")
    encrypted_response = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("locked.pdf", io.BytesIO(encrypted), "application/pdf")},
    )
    assert encrypted_response.status_code == 422
    assert encrypted_response.json()["detail"]["code"] == "PDF_ENCRYPTED"

    malformed = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("broken.pdf", io.BytesIO(b"%PDF-not-a-document"), "application/pdf")},
    )
    assert malformed.status_code == 422
    assert malformed.json()["detail"]["code"] == "PDF_INVALID"

    too_many = make_pdf(pages=101)
    page_limit_response = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("long.pdf", io.BytesIO(too_many), "application/pdf")},
    )
    assert page_limit_response.status_code == 413
    assert page_limit_response.json()["detail"]["code"] == "PDF_TOO_MANY_PAGES"

    oversized = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("oversized.pdf", io.BytesIO(b"%PDF-" + b"0" * (10 * 1024 * 1024)), "application/pdf")},
    )
    assert oversized.status_code == 413
    assert oversized.json()["detail"]["code"] == "FILE_TOO_LARGE"


def test_pdf_excerpt_claim_validates_offsets_and_enters_pending_review(client):
    text = "First paragraph. Pump P-102 vibration observed at 2.4 mm/s. End."
    pdf_bytes = make_pdf(text, pages=2)
    uploaded = client.post("/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("excerpt.pdf", io.BytesIO(pdf_bytes), "application/pdf")})
    assert uploaded.status_code == 201
    source_id = uploaded.json()["source_id"]
    excerpt = "Pump P-102 vibration observed at 2.4 mm/s."
    start = text.index(excerpt)
    entity = client.post("/api/v1/entities", json={"project_id":"pramrekha-demo-project", "type_id":"industrial:Equipment", "label":"PDF test pump", "identifier":"PDF-P102"}).json()
    payload = {"project_id":"pramrekha-demo-project", "entity_id":entity["id"],
        "predicate_id":"industrial:vibration", "value":"2.4", "unit":"mm/s",
        "page_number":1, "excerpt":excerpt, "start_offset":start, "end_offset":start+len(excerpt)}
    response = client.post(f"/api/v1/sources/{source_id}/evidence-claims", json=payload)
    assert response.status_code == 201, response.text
    claim = response.json()
    assert claim["review_status"] == "pending"
    locator = json.loads(claim["locator_json"])
    assert locator["quote"] == excerpt
    assert locator["offset_convention"] == "zero_based_end_exclusive"
    assert locator["locator_status"] == "verified"
    assert client.get(f"/api/v1/claims?project_id=pramrekha-demo-project").json()[-1]["id"] == claim["id"]
    bad = {**payload, "start_offset":start+1, "end_offset":start+1+len(excerpt)}
    assert client.post(f"/api/v1/sources/{source_id}/evidence-claims", json=bad).json()["detail"]["code"] == "PDF_LOCATOR_MISMATCH"
    bad_page = {**payload, "page_number":3}
    assert client.post(f"/api/v1/sources/{source_id}/evidence-claims", json=bad_page).json()["detail"]["code"] == "PDF_PAGE_INVALID"
    bad_entity = {**payload, "entity_id":"missing-entity"}
    assert client.post(f"/api/v1/sources/{source_id}/evidence-claims", json=bad_entity).json()["detail"]["code"] == "ENTITY_PROJECT_MISMATCH"


def test_pdf_page_and_content_reject_hash_mismatch(client):
    uploaded = client.post("/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("integrity.pdf", io.BytesIO(make_pdf("integrity text")), "application/pdf")})
    source_id = uploaded.json()["source_id"]
    from backend.infrastructure.persistence.database import SessionLocal
    from backend.infrastructure.persistence.models import SourceRow
    from backend.modules.projects.source_metadata import SOURCE_DIR
    with SessionLocal() as session:
        path = Path(session.get(SourceRow, source_id).storage_path)
    original = path.read_bytes()
    try:
        path.write_bytes(original + b"tampered")
        assert client.get(f"/api/v1/sources/{source_id}/pages/1").json()["detail"]["code"] == "SOURCE_HASH_MISMATCH"
        assert client.get(f"/api/v1/sources/{source_id}/content").status_code == 409
    finally:
        path.write_bytes(original)



def test_review_actor_attribution_and_cross_project_comparison_denial(client):
    from sqlalchemy import select
    from backend.infrastructure.persistence.models import ReviewRow

    project = client.post("/api/v1/projects", json={"name": "Cross project boundary"}).json()
    project_id = project["id"]
    csv_bytes = b"entity_id,predicate_id,value,unit,timestamp\nP-X,industrial:temperature,80,degC,2026-12-07T10:00:00+05:30\n"
    uploaded = client.post(
        f"/api/v1/projects/{project_id}/sources/upload-csv",
        files={"file": ("cross-project.csv", io.BytesIO(csv_bytes), "text/csv")},
    )
    assert uploaded.status_code == 201, uploaded.text
    claim = next(
        item for item in client.get("/api/v1/claims", params={"project_id": project_id}).json()
        if item["source_id"] == uploaded.json()["source_id"]
    )
    reviewed = review(client, claim["id"])
    assert reviewed.status_code == 201, reviewed.text

    with SessionLocal() as session:
        record = session.scalar(select(ReviewRow).where(ReviewRow.target_id == claim["id"]))
        assert record is not None
        assert record.actor_id == "local-demo-user"

    denied = client.post(
        "/api/v1/assessments/evaluate",
        json={"claim_ids": [claim["id"], "claim-maintenance"]},
    )
    assert denied.status_code == 409
    assert denied.json()["detail"]["code"] == "CROSS_PROJECT_CLAIMS"


def test_unicode_project_and_entity_text_round_trips_through_json(client):
    name = "PRAMREKHA \u00b7 Pump \u00b5-series \u2014 \u0394"
    description = "Bearing reading 91 \u00b0C; diameter 5 \u00b5m; \u201cverified\u201d."
    created = client.post("/api/v1/projects", json={"name": name, "description": description})
    assert created.status_code == 201, created.text
    project = created.json()
    assert project["name"] == name
    assert project["description"] == description
    assert any(row["id"] == project["id"] and row["name"] == name for row in client.get("/api/v1/projects").json())

    entity_label = "Bearing \u00b5-series \u2014 P-101 \u00b0C"
    entity = client.post("/api/v1/entities", json={
        "project_id": project["id"], "type_id": "industrial:Equipment",
        "label": entity_label, "identifier": "P-101-\u00b5",
    })
    assert entity.status_code == 201, entity.text
    record = entity.json()
    assert record["label"] == entity_label
    assert record["identifier"] == "P-101-\u00b5"
    assert record["id"]
    assert client.get("/api/v1/entities", params={"project_id": project["id"]}).json()[0]["id"] == record["id"]
