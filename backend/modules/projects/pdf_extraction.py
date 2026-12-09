"""Bounded PDF page extraction with optional local OCR for image-only pages."""

from dataclasses import dataclass
from io import BytesIO
from threading import RLock
from importlib.metadata import PackageNotFoundError, version
from importlib.util import find_spec

import pypdf
from pypdf import PdfReader


MAX_PDF_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 100
MAX_PAGE_TEXT_CHARS = 100_000
MAX_DOCUMENT_TEXT_CHARS = 1_000_000


class PdfInputError(ValueError):
    def __init__(self, code: str, message: str, status_code: int = 422):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str
    status: str
    extractor_name: str = "pypdf"
    extractor_version: str = pypdf.__version__
    ocr_confidence_mean: float | None = None


@dataclass(frozen=True)
class PdfExtraction:
    pages: list[ExtractedPage]
    page_count: int
    extractor_name: str = "pypdf"
    extractor_version: str = pypdf.__version__
    ocr_available: bool = False


_ocr_engine = None
_ocr_lock = RLock()


def _get_ocr_engine():
    """Load the CPU OCR engine only when an image-only PDF page needs it."""
    global _ocr_engine
    with _ocr_lock:
        if _ocr_engine is None:
            from rapidocr import RapidOCR
            _ocr_engine = RapidOCR()
        return _ocr_engine


def _ocr_page(content: bytes, page_number: int) -> tuple[str, float | None]:
    """Render one page locally and return OCR text plus an uncalibrated mean score."""
    import numpy as np
    import pypdfium2 as pdfium

    with pdfium.PdfDocument(BytesIO(content)) as document:
        page = document[page_number - 1]
        bitmap = page.render(scale=2.0, rev_byteorder=False)
        image = np.asarray(bitmap.to_pil().convert("RGB"))
    result = _get_ocr_engine()(image)
    if not result or not result.txts:
        return "", None
    lines = [str(text).strip() for text in result.txts if str(text).strip()]
    scores = [float(score) for text, score in zip(result.txts, result.scores) if str(text).strip()]
    return "\n".join(lines), (sum(scores) / len(scores) if scores else None)


def extract_pdf_pages(content: bytes) -> PdfExtraction:
    if b"%PDF-" not in content[:1024]:
        raise PdfInputError("PDF_INVALID", "The file does not have a valid PDF header.")
    try:
        reader = PdfReader(BytesIO(content), strict=False)
        if reader.is_encrypted:
            raise PdfInputError("PDF_ENCRYPTED", "Password-protected PDFs are not supported.")
        page_count = len(reader.pages)
    except PdfInputError:
        raise
    except Exception as exc:
        raise PdfInputError("PDF_INVALID", "The PDF could not be read.") from exc

    if page_count == 0:
        raise PdfInputError("PDF_EMPTY", "The PDF contains no pages.")
    if page_count > MAX_PDF_PAGES:
        raise PdfInputError("PDF_TOO_MANY_PAGES", f"PDFs are limited to {MAX_PDF_PAGES} pages.", 413)

    pages: list[ExtractedPage] = []
    total_chars = 0
    ocr_available = find_spec("rapidocr") is not None and find_spec("pypdfium2") is not None
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            pages.append(ExtractedPage(page_number, "", "failed"))
            continue

        extractor_name = "pypdf"
        extractor_version = pypdf.__version__
        ocr_confidence_mean = None
        status = "complete" if text.strip() else "no_text"
        if not text.strip():
            try:
                with _ocr_lock:
                    text, ocr_confidence_mean = _ocr_page(content, page_number)
                if text.strip():
                    extractor_name = "rapidocr"
                    extractor_version = version("rapidocr")
                    status = "ocr_review_required"
                else:
                    status = "no_text"
            except (ImportError, PackageNotFoundError):
                ocr_available = False
                status = "no_text"
            except Exception:
                status = "ocr_failed"

        remaining = max(0, MAX_DOCUMENT_TEXT_CHARS - total_chars)
        page_limit = min(MAX_PAGE_TEXT_CHARS, remaining)
        truncated = len(text) > page_limit
        if truncated:
            text = text[:page_limit]
        total_chars += len(text)
        if status not in {"ocr_review_required", "ocr_failed"}:
            status = "no_text" if not text.strip() else ("truncated" if truncated else "complete")
        elif truncated:
            status = "ocr_review_required"
        pages.append(ExtractedPage(page_number, text, status, extractor_name, extractor_version, ocr_confidence_mean))

    any_ocr = any(page.extractor_name == "rapidocr" for page in pages)
    try:
        ocr_version = version("rapidocr") if any_ocr else ""
    except PackageNotFoundError:
        ocr_version = ""
    return PdfExtraction(
        pages=pages, page_count=page_count,
        extractor_name="pypdf+rapidocr" if any_ocr else "pypdf",
        extractor_version=f"{pypdf.__version__}; rapidocr {ocr_version}" if any_ocr else pypdf.__version__,
        ocr_available=ocr_available,
    )
