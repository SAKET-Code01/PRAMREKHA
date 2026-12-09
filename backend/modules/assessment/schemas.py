from typing import Literal

from pydantic import BaseModel, Field


class EvaluateRequest(BaseModel):
    claim_ids: list[str] = Field(min_length=2, max_length=2)


class ReasonOut(BaseModel):
    code: str
    message: str
    evidence_refs: list[str] = Field(default_factory=list)


class AssessmentOut(BaseModel):
    id: str
    claim_ids: list[str]
    comparability: Literal["pass", "conditional", "fail", "unknown"]
    relation: Literal["contradicts", "supports", "compatible_nonidentical", "no_direct_relation", "unresolved"]
    reasons: list[ReasonOut]
    confidence: None = None
    policy_version: str
