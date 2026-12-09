from fastapi import APIRouter, HTTPException

from backend.infrastructure.persistence.database import SessionLocal
from backend.modules.assessment.schemas import AssessmentOut, EvaluateRequest
from backend.modules.assessment.service import evaluate_pair, list_assessments

router = APIRouter(tags=["assessments"])


@router.post("/assessments/evaluate", response_model=AssessmentOut)
def evaluate(request: EvaluateRequest) -> AssessmentOut:
    with SessionLocal() as session:
        try:
            return evaluate_pair(session, request.claim_ids)
        except ValueError as exc:
            code = str(exc)
            if code == "CROSS_PROJECT_CLAIMS":
                raise HTTPException(409, detail={"code": code, "message": "Claims from different projects cannot be compared."}) from exc
            raise HTTPException(404, detail={"code": code, "message": "One or more claims were not found."}) from exc


@router.get("/assessments", response_model=list[AssessmentOut])
def assessments() -> list[AssessmentOut]:
    with SessionLocal() as session:
        return list_assessments(session)
