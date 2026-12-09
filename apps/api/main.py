from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.core.request_limits import RequestBodyLimitMiddleware
from backend.modules.projects.api import MAX_CSV_BYTES, MAX_PDF_BYTES, MAX_XLSX_BYTES, MAX_IMAGE_BYTES

from backend.infrastructure.persistence.database import init_db
from backend.modules.assessment.api import router as assessment_router
from backend.modules.entities.api import router as entity_router
from backend.modules.projects.api import router as project_router
from backend.modules.review.api import router as review_router

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


def configured_cors_origins() -> list[str]:
    """Explicit browser origins; comma-separated override for deployment/dev."""
    raw = os.getenv("PRAMREKHA_CORS_ORIGINS")
    if raw is None:
        return [
            "http://localhost:5173", "http://127.0.0.1:5173",
            "http://localhost:5181", "http://127.0.0.1:5181",
            "http://localhost:5182", "http://127.0.0.1:5182",
        ]
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


app = FastAPI(title="PRAMREKHA API", version="0.1.0", openapi_url="/api/v1/openapi.json", docs_url="/docs", redoc_url="/redoc", lifespan=lifespan)
app.add_middleware(
    RequestBodyLimitMiddleware,
    max_bytes=max(MAX_CSV_BYTES, MAX_PDF_BYTES, MAX_XLSX_BYTES, MAX_IMAGE_BYTES) + 64 * 1024,
    limited_path_prefixes=("/api/v1/projects/",),
)
# Keep CORS outermost so browser clients can read API error responses.
app.add_middleware(
    CORSMiddleware,
    allow_origins=configured_cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)
app.include_router(project_router, prefix="/api/v1")
app.include_router(entity_router, prefix="/api/v1")
app.include_router(assessment_router, prefix="/api/v1")
app.include_router(review_router, prefix="/api/v1")
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "pramrekha-api"}
