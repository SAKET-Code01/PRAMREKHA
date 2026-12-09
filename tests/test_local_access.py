def test_local_api_is_available_without_authorization_header(client):
    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/projects").status_code == 200
    assert client.get("/api/v1/ontology").status_code == 200
    created = client.post("/api/v1/projects", json={"name": "Unauthenticated local access"})
    assert created.status_code == 201, created.text


def test_interactive_api_docs_remain_available_for_local_development(client):
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
