import json
import math
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.infrastructure.persistence.models import ActivityRow, AssessmentRow, ClaimRow
from backend.modules.assessment.schemas import AssessmentOut, ReasonOut

POLICY_VERSION = "comparability-v2"

# Explicitly supported physical dimensions and scale-to-base factors. No offset or
# engineering tolerance is inferred. Add units only with reviewed reference evidence.
UNIT_REGISTRY: dict[str, tuple[str, float]] = {
    "m": ("length", 1.0), "cm": ("length", 0.01), "mm": ("length", 0.001),
    "km": ("length", 1000.0), "in": ("length", 0.0254), "ft": ("length", 0.3048),
    "pa": ("pressure", 1.0), "kpa": ("pressure", 1000.0), "mpa": ("pressure", 1_000_000.0),
    "bar": ("pressure", 100_000.0),
    "w": ("power", 1.0), "kw": ("power", 1000.0), "mw": ("power", 1_000_000.0),
    "v": ("voltage", 1.0), "kv": ("voltage", 1000.0),
    "a": ("current", 1.0), "ma": ("current", 0.001),
    "c": ("temperature_celsius", 1.0), "°c": ("temperature_celsius", 1.0), "degc": ("temperature_celsius", 1.0),
    "f": ("temperature_fahrenheit", 1.0), "°f": ("temperature_fahrenheit", 1.0), "degf": ("temperature_fahrenheit", 1.0),
    "%": ("percentage", 1.0), "percent": ("percentage", 1.0),
}

PROPERTY_DIMENSIONS: dict[str, str] = {
    "temperature": "temperature", "industrial:temperature": "temperature",
    "length": "length", "diameter": "length", "crack_width": "length", "deflection": "length",
    "pressure": "pressure", "voltage": "voltage", "current": "current", "power": "power",
    "output": "power", "battery_health": "percentage",
}


def _normal(value: str | None) -> str | None:
    return value.strip().casefold() if value and value.strip() else None


def _dimension(predicate: str) -> str | None:
    return PROPERTY_DIMENSIONS.get(predicate.strip().casefold())


def _quantity(raw: str, unit: str | None, dimension: str) -> float | None:
    if dimension == "temperature":
        normalized = _normal(unit)
        if normalized in {"c", "°c", "degc"}:
            converter = lambda n: n
        elif normalized in {"f", "°f", "degf"}:
            converter = lambda n: (n - 32) * 5 / 9
        else:
            return None
    else:
        entry = UNIT_REGISTRY.get(_normal(unit) or "")
        if not entry or entry[0] != dimension:
            return None
        converter = lambda n: n * entry[1]
    try:
        value = converter(float(raw))
        return value if math.isfinite(value) else None
    except (ValueError, OverflowError):
        return None


def _contexts(claim: ClaimRow) -> dict[str, str]:
    try:
        locator = json.loads(claim.locator_json)
    except (TypeError, json.JSONDecodeError):
        return {}
    value = locator.get("operating_conditions", {})
    if not isinstance(value, dict):
        return {}
    normalized: dict[str, str] = {}
    for key, item in value.items():
        norm_key = _normal(str(key)) if key is not None else None
        norm_val = _normal(None if item is None else str(item))
        if norm_key and norm_val:
            normalized[norm_key] = norm_val
    return normalized


def evaluate_pair(session: Session, claim_ids: list[str]) -> AssessmentOut:
    rows = [session.get(ClaimRow, claim_id) for claim_id in claim_ids]
    if any(row is None for row in rows):
        raise ValueError("CLAIM_NOT_FOUND")
    left, right = rows
    if left.project_id != right.project_id:
        raise ValueError("CROSS_PROJECT_CLAIMS")

    reasons: list[ReasonOut] = []
    comparability = "pass"
    relation = "unresolved"
    dimension = _dimension(left.predicate_id)

    if left.review_status != "confirmed" or right.review_status != "confirmed":
        comparability = "unknown"
        reasons.append(ReasonOut(code="CLAIM_NOT_REVIEWED", message="Candidate claims must be reviewed before comparison."))
    elif not left.entity_id or left.entity_id != right.entity_id:
        comparability = "fail" if left.entity_id and right.entity_id else "unknown"
        reasons.append(ReasonOut(code="IDENTITY_MISMATCH" if comparability == "fail" else "IDENTITY_UNKNOWN", message="Claims do not have the same confirmed entity."))
    elif left.predicate_id != right.predicate_id:
        comparability = "fail"
        reasons.append(ReasonOut(code="PROPERTY_MISMATCH", message="Claims describe different predicates."))
    elif _normal(left.valid_time) != _normal(right.valid_time) or not _normal(left.valid_time):
        comparability = "unknown" if not left.valid_time or not right.valid_time else "fail"
        reasons.append(ReasonOut(code="TIME_UNKNOWN" if comparability == "unknown" else "TIME_NOT_ALIGNED", message="MVP policy requires identical explicit timestamps; interval reasoning is not enabled."))
    elif _contexts(left) != _contexts(right):
        comparability = "unknown"
        reasons.append(ReasonOut(code="OPERATING_CONTEXT_MISMATCH", message="Operating conditions differ or are not aligned; no condition normalization is defined."))
    elif left.source_id == right.source_id and left.value_raw == right.value_raw and left.unit_raw == right.unit_raw:
        relation = "no_direct_relation"
        reasons.append(ReasonOut(code="DUPLICATE_EVIDENCE", message="Claims repeat the same value, unit, time and source; duplicate evidence is not independent corroboration."))
    elif dimension is None:
        comparability = "unknown"
        reasons.append(ReasonOut(code="PROPERTY_SEMANTICS_UNKNOWN", message="No reviewed quantity dimension is registered for this property."))
    else:
        a = _quantity(left.value_raw, left.unit_raw, dimension)
        b = _quantity(right.value_raw, right.unit_raw, dimension)
        if a is None or b is None:
            comparability = "unknown"
            reasons.append(ReasonOut(code="UNIT_OR_VALUE_UNKNOWN", message=f"A valid numeric value and supported unit for dimension '{dimension}' are required."))
        elif dimension == "temperature":
            delta = abs(a - b)
            if delta <= 0.05:
                relation = "compatible_nonidentical"
                reasons.append(ReasonOut(code="VALUE_EQUIVALENT", message="Temperature values agree after Celsius/Fahrenheit conversion within the configured 0.05 °C numeric tolerance."))
            else:
                relation = "contradicts"
                reasons.append(ReasonOut(code="VALUE_CONFLICT", message=f"Temperature values differ by {delta:.2f} °C; no engineering tolerance is inferred."))
        elif a == b:
            relation = "compatible_nonidentical"
            reasons.append(ReasonOut(code="VALUE_EQUAL", message=f"Values are equal after conversion to base {dimension} units; no tolerance was applied."))
        else:
            relation = "contradicts"
            reasons.append(ReasonOut(code="VALUE_CONFLICT", message=f"Values differ after conversion to base {dimension} units; no engineering tolerance was applied."))

    assessment_id = str(uuid4())
    session.add(AssessmentRow(id=assessment_id, claim_a_id=left.id, claim_b_id=right.id, comparability=comparability, relation=relation, reasons_json=json.dumps([reason.model_dump() for reason in reasons]), policy_version=POLICY_VERSION, confidence_json=None))
    session.add(ActivityRow(id=str(uuid4()), kind="assess", used_ids_json=json.dumps(claim_ids), generated_ids_json=json.dumps([assessment_id])))
    session.commit()
    return AssessmentOut(id=assessment_id, claim_ids=claim_ids, comparability=comparability, relation=relation, reasons=reasons, confidence=None, policy_version=POLICY_VERSION)


def list_assessments(session: Session) -> list[AssessmentOut]:
    records = session.scalars(select(AssessmentRow).order_by(AssessmentRow.created_at.desc())).all()
    return [AssessmentOut(id=r.id, claim_ids=[r.claim_a_id, r.claim_b_id], comparability=r.comparability, relation=r.relation, reasons=[ReasonOut(**item) for item in json.loads(r.reasons_json)], confidence=None, policy_version=r.policy_version) for r in records]
