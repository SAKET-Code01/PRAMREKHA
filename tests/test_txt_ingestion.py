def test_txt_upload_verified_text_and_claim_locators(client):
    project = client.post("/api/v1/projects", json={"name": "TXT evidence test"}).json()
    entity = client.post("/api/v1/entities", json={"project_id": project["id"], "type_id": "industrial:Equipment", "label": "TXT unit", "identifier": "TXT-1"}).json()
    content = "Temperature was 81 °C.\nSecond line.".encode("utf-8")
    uploaded = client.post(f"/api/v1/projects/{project['id']}/sources/upload-txt", files={"file": ("note.txt", content, "text/plain")})
    assert uploaded.status_code == 201, uploaded.text
    source = uploaded.json()
    assert source["character_count"] == len(content.decode())
    assert client.get(f"/api/v1/sources/{source['source_id']}/content").content == content
    retrieved_response = client.get(f"/api/v1/sources/{source['source_id']}/text")
    assert retrieved_response.status_code == 200
    retrieved = retrieved_response.json()
    assert retrieved["text"] == content.decode()
    excerpt = "81 °C"
    start = retrieved["text"].index(excerpt)
    payload = {"project_id": project["id"], "entity_id": entity["id"], "predicate_id": "industrial:temperature", "value": "81", "unit": "°C", "excerpt": excerpt, "start_offset": start, "end_offset": start + len(excerpt)}
    claim_response = client.post(f"/api/v1/sources/{source['source_id']}/text-claims", json=payload)
    assert claim_response.status_code == 201, claim_response.text
    claim = claim_response.json()
    assert claim["review_status"] == "pending"
    assert claim["locator"]["locator_status"] == "verified"
    assert claim["locator"]["quote"] == excerpt
    assert claim["locator"]["source_sha256"] == source["sha256"]
    mismatch = {**payload, "excerpt": "81"}
    assert client.post(f"/api/v1/sources/{source['source_id']}/text-claims", json=mismatch).json()["detail"]["code"] == "TXT_LOCATOR_INVALID"


def test_txt_upload_rejects_invalid_utf8_empty_and_unsupported(client):
    project = client.post("/api/v1/projects", json={"name": "TXT validation test"}).json()
    url = f"/api/v1/projects/{project['id']}/sources/upload-txt"
    assert client.post(url, files={"file": ("bad.txt", b"\xff", "text/plain")}).status_code == 422
    assert client.post(url, files={"file": ("empty.txt", b" \n", "text/plain")}).json()["detail"]["code"] == "TXT_EMPTY"
    assert client.post(url, files={"file": ("bad.csv", b"text", "text/plain")}).status_code == 415
