import json
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.infrastructure.persistence.database import SessionLocal
from backend.infrastructure.persistence.models import ActivityRow, ClaimRow, ReviewRow

router = APIRouter(tags=["reviews"])


class ReviewRequest(BaseModel):
    action: str
    reason: str | None = Field(default=None, max_length=1000)


@router.post("/claims/{claim_id}/reviews", status_code=201)
def review_claim(claim_id: str, request: ReviewRequest) -> dict:
    if request.action not in {"confirm", "reject", "defer"}:
        raise HTTPException(422, detail={"code": "INVALID_REVIEW_ACTION", "message": "Action must be confirm, reject, or defer."})
    with SessionLocal() as session:
        claim = session.get(ClaimRow, claim_id)
        if not claim:
            raise HTTPException(404, detail={"code": "CLAIM_NOT_FOUND", "message": "Claim not found."})
        review_id = str(uuid4())
        session.add(ReviewRow(id=review_id, target_id=claim_id, action=request.action, reason=request.reason))
        session.add(ActivityRow(id=str(uuid4()), kind="review", used_ids_json=json.dumps([claim_id]), generated_ids_json=json.dumps([review_id])))
        claim.review_status = {"confirm": "confirmed", "reject": "rejected", "defer": "pending"}[request.action]
        session.commit()
        return {"id": review_id, "target_id": claim_id, "action": request.action, "reason": request.reason, "review_status": claim.review_status}
