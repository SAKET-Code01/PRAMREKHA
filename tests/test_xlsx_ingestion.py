from __future__ import annotations

import hashlib
import io
import json
from datetime import datetime

from openpyxl import Workbook

from backend.modules.projects.api import MAX_XLSX_BYTES


def workbook_bytes(sheets: dict[str, list[list[object]]]) -> bytes:
    workbook = Workbook()
    first = True
    for name, rows in sheets.items():
        sheet = workbook.active if first else workbook.create_sheet()
        first = False
        sheet.title = name
        for row in rows:
            sheet.append(row)
    out = io.BytesIO()
    workbook.save(out)
    return out.getvalue()


def new_project(client):
    response = client.post("/api/v1/projects", json={"name": "XLSX workflow test"})
    assert response.status_code == 201, response.text
    project_id = response.json()["id"]
    entity = client.post("/api/v1/entities", json={"project_id": project_id, "type_id": "industrial:Equipment", "label": "Pump 101", "identifier": "P-101"})
    assert entity.status_code == 201, entity.text
    return project_id, entity.json()["id"]


def upload_xlsx(client, project_id, content, filename="readings.xlsx"):
    return client.post(f"/api/v1/projects/{project_id}/sources/upload-xlsx", files={"file": (filename, io.BytesIO(content), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")})


def test_xlsx_upload_lists_sheets_preview_and_selected_sheet_claim_workflow(client):
    project_id, entity_id = new_project(client)
    content = workbook_bytes({
        "Readings": [["entity_id", "predicate_id", "value", "unit", "timestamp"], ["P-101", "industrial:bearing-temperature", 68.5, "degC", datetime(2026, 12, 9, 10, 0)], [None, None, None, None, None], ["P-101", "industrial:bearing-temperature", 72, "degC", datetime(2026, 12, 9, 11, 0)]],
        "Notes": [["note"], ["inspection complete"]],
    })
    uploaded = upload_xlsx(client, project_id, content)
    assert uploaded.status_code == 201, uploaded.text
    source = uploaded.json()
    assert source["sha256"] == hashlib.sha256(content).hexdigest()
    assert [(s["name"], s["row_count"]) for s in source["worksheets"]] == [("Readings", 2), ("Notes", 1)]
    assert client.get("/api/v1/claims", params={"project_id": project_id}).json() == []

    preview_response = client.get(f"/api/v1/sources/{source['source_id']}/xlsx-preview", params={"worksheet": "Readings"})
    assert preview_response.status_code == 200, preview_response.text
    preview = preview_response.json()
    assert preview["sha256"] == source["sha256"]
    assert [r["row_number"] for r in preview["worksheet"]["rows"]] == [2, 4]
    assert preview["worksheet"]["rows"][0]["cells"][2]["coordinate"] == "C2"
    assert preview["worksheet"]["rows"][0]["cells"][2]["value"] == 68.5
    assert preview["worksheet"]["rows"][0]["cells"][4]["value"] == "2026-12-09T10:00:00"

    created = client.post(f"/api/v1/sources/{source['source_id']}/xlsx-claims", json={"worksheet": "Readings"})
    assert created.status_code == 200, created.text
    assert created.json()["created_claims"] == 2
    assert created.json()["review_status"] == "pending"
    claims = client.get("/api/v1/claims", params={"project_id": project_id}).json()
    assert len(claims) == 2
    claim = claims[0]
    locator = json.loads(claim["locator_json"])
    assert claim["review_status"] == "pending"
    assert claim["entity_id"] == entity_id
    assert locator["source_id"] == source["source_id"]
    assert locator["source_sha256"] == source["sha256"]
    assert locator["sheet_name"] == "Readings"
    assert locator["row_number"] == 2
    assert locator["field_locators"]["value"]["cell_coordinate"] == "C2"
    assert locator["field_locators"]["value"]["column_name"] == "value"
    duplicate = client.post(f"/api/v1/sources/{source['source_id']}/xlsx-claims", json={"worksheet": "Readings"})
    assert duplicate.status_code == 409
    assert len(client.get("/api/v1/claims", params={"project_id": project_id}).json()) == 2
    other_sheet = client.post(f"/api/v1/sources/{source['source_id']}/xlsx-claims", json={"worksheet": "Notes"})
    assert other_sheet.status_code == 422
    assert client.get(f"/api/v1/sources/{source['source_id']}/xlsx-preview", params={"worksheet": "missing"}).status_code == 422


def test_xlsx_formula_is_preserved_and_not_used_as_claim_value(client):
    project_id, _ = new_project(client)
    content = workbook_bytes({"Formulas": [["entity_id", "predicate_id", "value"], ["P-101", "industrial:temperature", "=SUM(1,2)"]]})
    uploaded = upload_xlsx(client, project_id, content).json()
    preview = client.get(f"/api/v1/sources/{uploaded['source_id']}/xlsx-preview", params={"worksheet": "Formulas"}).json()["worksheet"]
    formula_cell = preview["rows"][0]["cells"][2]
    assert formula_cell["formula"] == "=SUM(1,2)"
    assert formula_cell["value"] is None
    assert formula_cell["cached_value"] is None
    assert formula_cell["cached_value_available"] is False
    result = client.post(f"/api/v1/sources/{uploaded['source_id']}/xlsx-claims", json={"worksheet": "Formulas"})
    assert result.status_code == 200
    assert result.json()["created_claims"] == 0
    assert result.json()["excluded_rows"][0]["row_number"] == 2
    assert client.get("/api/v1/claims", params={"project_id": project_id}).json() == []
    assert client.post(f"/api/v1/sources/{uploaded['source_id']}/xlsx-claims", json={"worksheet": "Formulas"}).status_code == 409


def test_xlsx_empty_sheets_duplicate_headers_and_malformed_file(client):
    project_id, _ = new_project(client)
    content = workbook_bytes({"Empty": [], "Duplicate": [["entity_id", "predicate_id", "value", "value"], ["P-101", "industrial:x", "1", "2"]]})
    uploaded = upload_xlsx(client, project_id, content)
    assert uploaded.status_code == 201, uploaded.text
    source = uploaded.json()
    assert source["worksheets"][0]["row_count"] == 0
    duplicate_preview = client.get(f"/api/v1/sources/{source['source_id']}/xlsx-preview", params={"worksheet": "Duplicate"}).json()["worksheet"]
    assert duplicate_preview["duplicate_headers"] == ["value"]
    assert duplicate_preview["claim_capable"] is False
    assert client.post(f"/api/v1/sources/{source['source_id']}/xlsx-claims", json={"worksheet": "Duplicate"}).status_code == 422
    assert upload_xlsx(client, project_id, b"not a workbook").status_code == 422
    assert upload_xlsx(client, project_id, b"not xlsx", "bad.csv").status_code == 415


def test_xlsx_upload_enforces_ten_mib_limit(client):
    project_id, _ = new_project(client)
    oversized = b"x" * (MAX_XLSX_BYTES + 1)
    response = upload_xlsx(client, project_id, oversized)
    assert response.status_code == 413
    assert response.json()["detail"]["code"] in {"FILE_TOO_LARGE", "REQUEST_TOO_LARGE"}
