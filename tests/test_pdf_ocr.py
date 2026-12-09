"""Scanned-PDF OCR remains derived, page-located text requiring review."""
import hashlib
import io
import importlib.util

import pytest
from PIL import Image, ImageDraw, ImageFont

from backend.infrastructure.persistence.database import SessionLocal
from backend.infrastructure.persistence.models import EntityRow
from backend.modules.projects.pdf_extraction import extract_pdf_pages


def scanned_pdf_bytes(text: str = "SYNTHETIC TEST Pump P-101 bearing 92 C") -> bytes:
    image = Image.new("RGB", (1800, 500), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 76)
    except OSError:
        font = ImageFont.load_default()
    draw.text((60, 180), text, fill="black", font=font)
    output = io.BytesIO()
    image.save(output, format="PDF", resolution=160)
    return output.getvalue()


@pytest.mark.skipif(
    importlib.util.find_spec("rapidocr") is None or importlib.util.find_spec("pypdfium2") is None,
    reason="Install optional requirements-ocr.txt for OCR integration coverage",
)
def test_image_only_pdf_ocr_is_page_traced_and_creates_only_pending_human_claim(client):
    content = scanned_pdf_bytes()
    uploaded = client.post(
        "/api/v1/projects/pramrekha-demo-project/sources/upload-pdf",
        files={"file": ("synthetic-scan.pdf", io.BytesIO(content), "application/pdf")},
    )
    assert uploaded.status_code == 201, uploaded.text
    source = uploaded.json()
    assert source["sha256"] == hashlib.sha256(content).hexdigest()
    assert source["candidate_claims"] == 0
    assert source["processing_status"] == "partial"
    assert source["extractor"]["name"] == "pypdf+rapidocr"
    listed_source = client.get(f"/api/v1/sources/{source['source_id']}").json()
    assert listed_source["pages_with_text"] == 1

    page = client.get(f"/api/v1/sources/{source['source_id']}/pages/1").json()
    assert page["locator"] == {"kind": "pdf_page", "source_id": source["source_id"], "page_number": 1}
    assert "Pump P-101" in page["text"]
    assert page["extraction_status"] == "ocr_review_required"
    assert page["extractor"]["name"] == "rapidocr"
    assert 0 <= page["ocr_confidence_mean"] <= 1
    assert "uncalibrated" in page["confidence_note"].lower()
    assert client.get(f"/api/v1/sources/{source['source_id']}/content").content == content

    with SessionLocal() as session:
        entity = session.query(EntityRow).filter_by(project_id="pramrekha-demo-project").first()
        if entity is None:
            entity = EntityRow(id="ocr-test-pump", project_id="pramrekha-demo-project", type_id="industrial:Equipment", label="OCR test pump", identifier="OCR-P-101")
            session.add(entity)
            session.commit()
        entity_id = entity.id
    excerpt = page["text"].splitlines()[0]
    claim = client.post(f"/api/v1/sources/{source['source_id']}/evidence-claims", json={
        "project_id": "pramrekha-demo-project", "entity_id": entity_id,
        "predicate_id": "industrial:temperature", "value": "92", "unit": "degC",
        "page_number": 1, "excerpt": excerpt, "start_offset": 0, "end_offset": len(excerpt),
    })
    assert claim.status_code == 201, claim.text
    assert claim.json()["review_status"] == "pending"
    locator = __import__("json").loads(claim.json()["locator_json"])
    assert locator["source_id"] == source["source_id"]
    assert locator["source_sha256"] == source["sha256"]
    assert locator["page_number"] == 1
    assert locator["extraction_method"] == "rapidocr"


def test_ocr_page_fields_have_explicit_review_status_and_no_false_confidence_claim():
    if importlib.util.find_spec("rapidocr") is None or importlib.util.find_spec("pypdfium2") is None:
        pytest.skip("Install optional requirements-ocr.txt for OCR extraction coverage")
    result = extract_pdf_pages(scanned_pdf_bytes())
    page = result.pages[0]
    assert page.extractor_name == "rapidocr"
    assert page.status == "ocr_review_required"
    assert page.ocr_confidence_mean is not None
    assert "Pump P-101" in page.text
