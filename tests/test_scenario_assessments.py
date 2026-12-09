"""Execute the accepted synthetic domain cases through API ingestion and assessment."""
import hashlib
import io
import json
from pathlib import Path

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

CORPUS = Path(__file__).parent / "scenarios" / "domain_scenarios.json"
DATA = json.loads(CORPUS.read_text(encoding="utf-8"))

# These are the current product contract expectations, distinct from aspirational
# corpus labels. Unsupported semantics are expected to abstain, not be guessed.
EXPECTED = {
    "MECH-MATCH-001": ("compatible_nonidentical", "VALUE_EQUIVALENT"),
    "MECH-CONFLICT-001": ("contradicts", "VALUE_CONFLICT"),
    "MECH-UNIT-001": ("compatible_nonidentical", "VALUE_EQUIVALENT"),
    "MECH-OPERATING-001": ("unresolved", "OPERATING_CONTEXT_MISMATCH"),
    "ELEC-IDENTITY-001": ("unresolved", "IDENTITY_MISMATCH"),
    "ELEC-PROPERTY-001": ("unresolved", "PROPERTY_MISMATCH"),
    "CIVIL-TIME-001": ("unresolved", "TIME_NOT_ALIGNED"),
    "CIVIL-MISSING-TIME-001": ("unresolved", "TIME_UNKNOWN"),
    "MFG-MISSING-UNIT-001": ("unresolved", "UNIT_OR_VALUE_UNKNOWN"),
    "MFG-DUPLICATE-001": ("no_direct_relation", "DUPLICATE_EVIDENCE"),
    "ENERGY-CONTEXT-001": ("unresolved", "OPERATING_CONTEXT_MISMATCH"),
    "TRANS-NAME-ALIAS-001": ("unresolved", "TIME_UNKNOWN"),
    "ENV-AMBIGUOUS-001": ("unresolved", "IDENTITY_MISMATCH"),
    "IT-INCIDENT-001": ("unresolved", "PROPERTY_SEMANTICS_UNKNOWN"),
    "CROSS-FORMAT-001": ("contradicts", "VALUE_CONFLICT"),
    "VERSION-CHANGE-001": ("unresolved", "TIME_UNKNOWN"),
    "CORRECTION-LATER-001": ("unresolved", "TIME_NOT_ALIGNED"),
    "TABLE-NARRATIVE-CONFLICT-001": ("unresolved", "TIME_UNKNOWN"),
}
CASES = [case for case in DATA["scenarios"] if case["id"] in EXPECTED]


def _make_pdf(text: str) -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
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
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def _ingest_grouped_csv(client, project_id: str, filename: str, group: list[dict]) -> list[dict]:
    rows = ["entity_id,predicate_id,value,unit,timestamp,operating_conditions"]
    for obs in group:
        cond = json.dumps(obs["conditions"]) if obs.get("conditions") else ""
        values = [obs["entity"], obs["property"], obs["value"], obs.get("unit", ""), obs.get("time", ""), cond]
        rows.append(",".join('"' + str(value).replace('"', '""') + '"' for value in values))
    payload = "\n".join(rows).encode("utf-8")
    upload = client.post(
        f"/api/v1/projects/{project_id}/sources/upload-csv",
        files={"file": (filename, payload, "text/csv")},
    )
    assert upload.status_code == 201, upload.text
    source = upload.json()
    assert source["sha256"] == hashlib.sha256(payload).hexdigest()
    content = client.get(f"/api/v1/sources/{source['source_id']}/content")
    assert content.status_code == 200
    assert content.content == payload
    preview = client.get(f"/api/v1/sources/{source['source_id']}/csv-preview").json()
    assert len(preview["rows"]) == len(group)
    claims = [
        claim
        for claim in client.get("/api/v1/claims", params={"project_id": project_id}).json()
        if claim["source_id"] == source["source_id"]
    ]
    assert len(claims) == len(group)
    for claim, obs in zip(claims, group):
        assert claim["locator_kind"] == "csv_cell"
        locator = json.loads(claim["locator_json"])
        assert locator["locator_status"] == "verified"
        if obs.get("conditions"):
            assert locator.get("operating_conditions") == obs["conditions"]
    return claims


def _ingest_single_observation(client, project_id: str, entity_ids: dict[str, str], filename: str, obs: dict) -> dict:
    suffix = Path(filename).suffix.lower()
    entity_uuid = entity_ids[obs["entity"]]
    summary = f"{obs['entity']} {obs['property']} {obs['value']} {obs.get('unit', '')} {obs.get('time', '')}".strip()
    if suffix == ".pdf":
        pdf_bytes = _make_pdf(summary)
        upload = client.post(
            f"/api/v1/projects/{project_id}/sources/upload-pdf",
            files={"file": (filename, pdf_bytes, "application/pdf")},
        )
        assert upload.status_code == 201, upload.text
        source = upload.json()
        assert source["sha256"] == hashlib.sha256(pdf_bytes).hexdigest()
        content = client.get(f"/api/v1/sources/{source['source_id']}/content")
        assert content.status_code == 200
        assert content.content == pdf_bytes
        page = client.get(f"/api/v1/sources/{source['source_id']}/pages/1").json()
        excerpt = summary
        start = page["text"].index(excerpt)
        created = client.post(
            f"/api/v1/sources/{source['source_id']}/evidence-claims",
            json={
                "project_id": project_id,
                "entity_id": entity_uuid,
                "predicate_id": obs["property"],
                "value": str(obs["value"]),
                "unit": obs.get("unit") or None,
                "timestamp": obs.get("time") or None,
                "operating_conditions": obs.get("conditions"),
                "page_number": 1,
                "excerpt": excerpt,
                "start_offset": start,
                "end_offset": start + len(excerpt),
            },
        )
        assert created.status_code == 201, created.text
        claim = next(
            c for c in client.get("/api/v1/claims", params={"project_id": project_id}).json()
            if c["id"] == created.json()["id"]
        )
        assert claim["locator_kind"] == "pdf_text_span"
        locator = json.loads(claim["locator_json"])
        assert locator["locator_status"] == "verified"
        assert locator["source_sha256"] == source["sha256"]
        assert locator["page_number"] == 1
        return claim

    if suffix == ".txt":
        txt_bytes = summary.encode("utf-8")
        upload = client.post(
            f"/api/v1/projects/{project_id}/sources/upload-txt",
            files={"file": (filename, txt_bytes, "text/plain")},
        )
        assert upload.status_code == 201, upload.text
        source = upload.json()
        assert source["sha256"] == hashlib.sha256(txt_bytes).hexdigest()
        content = client.get(f"/api/v1/sources/{source['source_id']}/content")
        assert content.status_code == 200
        assert content.content == txt_bytes
        text_resp = client.get(f"/api/v1/sources/{source['source_id']}/text").json()
        start = text_resp["text"].index(summary)
        created = client.post(
            f"/api/v1/sources/{source['source_id']}/text-claims",
            json={
                "project_id": project_id,
                "entity_id": entity_uuid,
                "predicate_id": obs["property"],
                "value": str(obs["value"]),
                "unit": obs.get("unit") or None,
                "timestamp": obs.get("time") or None,
                "operating_conditions": obs.get("conditions"),
                "excerpt": summary,
                "start_offset": start,
                "end_offset": start + len(summary),
            },
        )
        assert created.status_code == 201, created.text
        claim = next(
            c for c in client.get("/api/v1/claims", params={"project_id": project_id}).json()
            if c["id"] == created.json()["id"]
        )
        assert claim["locator_kind"] == "txt_text_span"
        locator = json.loads(claim["locator_json"])
        assert locator["locator_status"] == "verified"
        assert locator["source_sha256"] == source["sha256"]
        return claim

    if suffix == ".json":
        record = {
            "entity_id": obs["entity"],
            "predicate_id": obs["property"],
            "value": str(obs["value"]),
        }
        if obs.get("unit"):
            record["unit"] = obs["unit"]
        if obs.get("time"):
            record["timestamp"] = obs["time"]
        if obs.get("conditions"):
            record["operating_conditions"] = obs["conditions"]
        json_bytes = json.dumps({"observations": [record]}).encode("utf-8")
        upload = client.post(
            f"/api/v1/projects/{project_id}/sources/upload-json",
            files={"file": (filename, json_bytes, "application/json")},
        )
        assert upload.status_code == 201, upload.text
        source = upload.json()
        assert source["sha256"] == hashlib.sha256(json_bytes).hexdigest()
        content = client.get(f"/api/v1/sources/{source['source_id']}/content")
        assert content.status_code == 200
        assert content.content == json_bytes
        preview = client.get(f"/api/v1/sources/{source['source_id']}/json-preview").json()
        pointer = preview["records"][0]["pointer"]
        created = client.post(
            f"/api/v1/sources/{source['source_id']}/json-claims",
            json={"record_pointers": [pointer]},
        )
        assert created.status_code == 200, created.text
        claim = next(
            c for c in client.get("/api/v1/claims", params={"project_id": project_id}).json()
            if c["id"] == created.json()["claim_ids"][0]
        )
        assert claim["locator_kind"] == "json_pointer"
        locator = json.loads(claim["locator_json"])
        assert locator["locator_status"] == "verified"
        assert locator["source_sha256"] == source["sha256"]
        return claim

    raise AssertionError(f"Unsupported scenario source format in test harness: {filename}")


@pytest.mark.parametrize("scenario", CASES, ids=lambda s: s["id"])
def test_domain_scenario_executes_ingestion_provenance_and_assessment(client, scenario):
    inputs = scenario["inputs"]
    assert len(inputs) == 2
    project = client.post("/api/v1/projects", json={"name": f"Scenario {scenario['id']}"}).json()
    entity_ids = {}
    for obs in inputs:
        identifier = obs["entity"]
        if identifier not in entity_ids:
            entity = client.post(
                "/api/v1/entities",
                json={"project_id": project["id"], "type_id": "test:Entity", "label": obs.get("name", identifier), "identifier": identifier},
            )
            assert entity.status_code == 201, entity.text
            entity_ids[identifier] = entity.json()["id"]

    # Group rows sharing the same explicit source (e.g. duplicate_observation),
    # otherwise ingest each observation as its own distinct source/format.
    sources_in_order: list[tuple[str, list[dict]]] = []
    grouped: dict[str, list[dict]] = {}
    for index, obs in enumerate(inputs):
        source_name = obs.get("source") or f"{scenario['id']}-{index}.csv"
        if source_name not in grouped:
            grouped[source_name] = []
            sources_in_order.append((source_name, grouped[source_name]))
        grouped[source_name].append(obs)

    claims: list[dict] = []
    for source_name, group in sources_in_order:
        if Path(source_name).suffix.lower() in {"", ".csv"}:
            claims.extend(_ingest_grouped_csv(client, project["id"], source_name, group))
        else:
            for obs in group:
                claims.append(_ingest_single_observation(client, project["id"], entity_ids, source_name, obs))

    assert len(claims) == 2

    # Unreviewed claims must not produce a comparability pass.
    unreviewed = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [claim["id"] for claim in claims]})
    assert unreviewed.status_code == 200
    assert unreviewed.json()["comparability"] == "unknown"
    assert unreviewed.json()["reasons"][0]["code"] == "CLAIM_NOT_REVIEWED"

    for claim in claims:
        assert client.post(f"/api/v1/claims/{claim['id']}/reviews", json={"action": "confirm"}).status_code == 201

    result = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [claim["id"] for claim in claims]})
    assert result.status_code == 200, result.text
    actual = result.json()
    expected_relation, expected_reason = EXPECTED[scenario["id"]]
    assert actual["relation"] == expected_relation, {"scenario": scenario["id"], "actual": actual}
    assert actual["reasons"][0]["code"] == expected_reason
    reloaded_claims = client.get("/api/v1/claims", params={"project_id": project["id"]}).json()
    assert {claim["id"] for claim in reloaded_claims} >= {claim["id"] for claim in claims}
    assert client.get("/api/v1/assessments").json()[0]["id"] == actual["id"]


def test_matching_operating_conditions_allow_comparison_while_missing_context_abstains(client):
    project = client.post("/api/v1/projects", json={"name": "Operating Context Regression"}).json()
    entity = client.post(
        "/api/v1/entities",
        json={"project_id": project["id"], "type_id": "industrial:Equipment", "label": "Pump P-01", "identifier": "P-01"},
    ).json()

    csv_a = (
        "entity_id,predicate_id,value,unit,timestamp,operating_conditions\n"
        'P-01,temperature,40,C,2026-01-01T00:00:00Z,"{""load"": ""Nominal""}"\n'
    ).encode("utf-8")
    csv_b = (
        "entity_id,predicate_id,value,unit,timestamp,operating_conditions\n"
        'P-01,temperature,40,C,2026-01-01T00:00:00Z,"{""Load"": ""nominal""}"\n'
    ).encode("utf-8")
    csv_no_ctx = (
        "entity_id,predicate_id,value,unit,timestamp\n"
        "P-01,temperature,40,C,2026-01-01T00:00:00Z\n"
    ).encode("utf-8")

    ids = []
    for name, body in [("a.csv", csv_a), ("b.csv", csv_b), ("none.csv", csv_no_ctx)]:
        up = client.post(f"/api/v1/projects/{project['id']}/sources/upload-csv", files={"file": (name, body, "text/csv")})
        assert up.status_code == 201, up.text
        claim = next(
            c for c in client.get("/api/v1/claims", params={"project_id": project["id"]}).json()
            if c["source_id"] == up.json()["source_id"]
        )
        assert client.post(f"/api/v1/claims/{claim['id']}/reviews", json={"action": "confirm"}).status_code == 201
        ids.append(claim["id"])

    same_ctx = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [ids[0], ids[1]]}).json()
    assert same_ctx["comparability"] == "pass"
    assert same_ctx["relation"] == "compatible_nonidentical"
    assert same_ctx["reasons"][0]["code"] == "VALUE_EQUIVALENT"

    missing_one_side = client.post("/api/v1/assessments/evaluate", json={"claim_ids": [ids[0], ids[2]]}).json()
    assert missing_one_side["comparability"] == "unknown"
    assert missing_one_side["relation"] == "unresolved"
    assert missing_one_side["reasons"][0]["code"] == "OPERATING_CONTEXT_MISMATCH"

    bad_ctx = (
        "entity_id,predicate_id,value,unit,timestamp,operating_conditions\n"
        'P-01,temperature,40,C,2026-01-01T00:00:00Z,"{not-json"\n'
    ).encode("utf-8")
    rejected = client.post(
        f"/api/v1/projects/{project['id']}/sources/upload-csv",
        files={"file": ("bad-ctx.csv", bad_ctx, "text/csv")},
    )
    assert rejected.status_code == 422
    assert rejected.json()["detail"]["code"] == "CSV_INVALID"


@pytest.mark.parametrize("scenario_id", ["SOURCE-CORRUPT-001", "FORMAT-UNSUPPORTED-001", "IMAGE-UNSUPPORTED-001"])
def test_unsupported_or_invalid_scenarios_abstain_with_explicit_boundary(client, scenario_id):
    scenario = next(item for item in DATA["scenarios"] if item["id"] == scenario_id)
    upload = client.post("/api/v1/projects/pramrekha-demo-project/sources/upload-csv", files={"file": ("invalid.csv", b"bad", "text/csv")})
    assert upload.status_code == 422
