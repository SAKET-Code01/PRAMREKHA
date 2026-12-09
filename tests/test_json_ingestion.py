import hashlib
import json

from backend.modules.projects.api import MAX_JSON_BYTES


def create_project(client):
    response = client.post("/api/v1/projects", json={"name": "JSON evidence test"})
    assert response.status_code == 201
    project_id = response.json()["id"]
    entity = client.post("/api/v1/entities", json={"project_id": project_id, "type_id": "industrial:Equipment", "label": "Pump 101", "identifier": "P-101"})
    assert entity.status_code == 201
    return project_id, entity.json()["id"]


def upload_json(client, project_id, content, filename="readings.json", content_type="application/json"):
    return client.post(f"/api/v1/projects/{project_id}/sources/upload-json", files={"file": (filename, content, content_type)})


def test_json_nested_preview_selection_claim_review_and_provenance(client):
    project_id, entity_id = create_project(client)
    content = json.dumps({"measurements/group~x": [
        {"entity_id": "P-101", "predicate_id": "industrial:bearing-temperature", "value": 68.5, "unit": "degC", "timestamp": "2026-12-09T10:00:00+05:30"},
        {"entity_id": "P-101", "predicate_id": "industrial:bearing-temperature", "value": 93, "unit": "degC", "timestamp": "2026-12-09T10:01:00+05:30"},
    ]}, ensure_ascii=False).encode()
    uploaded = upload_json(client, project_id, content)
    assert uploaded.status_code == 201, uploaded.text
    source = uploaded.json()
    assert source["sha256"] == hashlib.sha256(content).hexdigest()
    assert source["record_count"] == 2
    preview_response = client.get(f"/api/v1/sources/{source['source_id']}/json-preview")
    assert preview_response.status_code == 200
    preview = preview_response.json()
    assert [row["pointer"] for row in preview["records"]] == ["/measurements~1group~0x/0", "/measurements~1group~0x/1"]
    assert preview["records"][0]["fields"]["value"] == 68.5

    created = client.post(f"/api/v1/sources/{source['source_id']}/json-claims", json={"record_pointers": [preview["records"][1]["pointer"]]})
    assert created.status_code == 200, created.text
    assert created.json()["created_claims"] == 1
    claim_id = created.json()["claim_ids"][0]
    claim = client.get("/api/v1/claims", params={"project_id": project_id}).json()[0]
    locator = json.loads(claim["locator_json"])
    assert claim["id"] == claim_id
    assert claim["review_status"] == "pending"
    assert claim["entity_id"] == entity_id
    assert locator["source_id"] == source["source_id"]
    assert locator["source_sha256"] == source["sha256"]
    assert locator["json_pointer"] == "/measurements~1group~0x/1"
    assert locator["field_locators"]["value"]["json_pointer"] == "/measurements~1group~0x/1/value"
    repeated = client.post(f"/api/v1/sources/{source['source_id']}/json-claims", json={"record_pointers": [preview["records"][1]["pointer"]]})
    assert repeated.status_code == 409
    review = client.post(f"/api/v1/claims/{claim_id}/reviews", json={"action": "confirm"})
    assert review.status_code in {200, 201}
    assert client.get("/api/v1/claims", params={"project_id": project_id}).json()[0]["review_status"] == "confirmed"


def test_json_ineligible_records_and_unselected_records_are_not_claimed(client):
    project_id, _ = create_project(client)
    content = b'{"records":[{"entity_id":"P-101","predicate_id":"industrial:temperature"},{"entity_id":"P-101","predicate_id":"industrial:temperature","value":12}]}'
    source = upload_json(client, project_id, content).json()
    preview = client.get(f"/api/v1/sources/{source['source_id']}/json-preview").json()
    assert preview["records"][0]["eligible"] is False
    assert "value" in preview["records"][0]["exclusion_reason"]
    assert preview["records"][1]["eligible"] is True
    response = client.post(f"/api/v1/sources/{source['source_id']}/json-claims", json={"record_pointers": [preview["records"][1]["pointer"]]})
    assert response.status_code == 200
    assert response.json()["created_claims"] == 1
    assert len(client.get("/api/v1/claims", params={"project_id": project_id}).json()) == 1


def test_json_rejects_malformed_duplicate_keys_scalar_roots_and_unsupported_files(client):
    project_id, _ = create_project(client)
    for content in (b"{bad json", b'{"a":1,"a":2}', b"NaN", b"42"):
        response = upload_json(client, project_id, content)
        assert response.status_code == 422
    response = upload_json(client, project_id, b"{}", filename="data.txt")
    assert response.status_code == 415
    response = upload_json(client, project_id, b"{}", content_type="application/pdf")
    assert response.status_code == 415


def test_json_upload_enforces_five_mib_limit(client):
    project_id, _ = create_project(client)
    response = upload_json(client, project_id, b" " * (MAX_JSON_BYTES + 1))
    assert response.status_code == 413
