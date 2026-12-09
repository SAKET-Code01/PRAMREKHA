import json
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select

from backend.infrastructure.persistence.database import SessionLocal
from backend.infrastructure.persistence.models import ActivityRow, ClaimRow, EntityRow, ProjectRow, SourceRow
from backend.modules.projects.source_metadata import source_list_item

router = APIRouter(tags=["entities"])


class EntityCreate(BaseModel):
    project_id: str = Field(min_length=1, max_length=36)
    type_id: str = Field(min_length=1, max_length=100)
    label: str = Field(min_length=1, max_length=200)
    identifier: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=2000)

    @field_validator("project_id", "type_id", "label", "identifier")
    @classmethod
    def trim_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank.")
        return value

    @field_validator("description")
    @classmethod
    def trim_description(cls, value: str) -> str:
        return value.strip()


class EntityOut(BaseModel):
    id: str
    project_id: str
    type_id: str
    label: str
    identifier: str
    description: str


@router.post("/entities", response_model=EntityOut, status_code=201)
def create_entity(request: EntityCreate) -> EntityOut:
    entity_id = str(uuid4())
    with SessionLocal() as session:
        if not session.get(ProjectRow, request.project_id):
            raise HTTPException(404, detail={"code": "PROJECT_NOT_FOUND", "message": "Project not found."})
        identifiers = session.scalars(select(EntityRow.identifier).where(
            EntityRow.project_id == request.project_id,
        )).all()
        if any(identifier.casefold() == request.identifier.casefold() for identifier in identifiers):
            raise HTTPException(409, detail={"code": "ENTITY_IDENTIFIER_EXISTS", "message": "An entity with this identifier already exists in the project."})
        entity = EntityRow(
            id=entity_id, project_id=request.project_id, type_id=request.type_id,
            label=request.label, identifier=request.identifier, description=request.description,
        )
        session.add(entity)
        # Resolve prior CSV mentions when an exact identifier becomes known.
        # Keep all other unmatched claims unresolved; normalized identifiers
        # are unique within a project (checked above).
        prior_claims = session.scalars(select(ClaimRow).where(
            ClaimRow.project_id == request.project_id,
            ClaimRow.entity_id.is_(None),
        )).all()
        for claim in prior_claims:
            try:
                locator = json.loads(claim.locator_json)
            except (TypeError, json.JSONDecodeError):
                continue
            mention = locator.get("entity_mention")
            if isinstance(mention, str) and mention.casefold() == request.identifier.casefold():
                claim.entity_id = entity_id
        session.add(ActivityRow(
            id=str(uuid4()), kind="create_entity", used_ids_json=json.dumps([request.project_id]),
            generated_ids_json=json.dumps([entity_id]),
        ))
        session.commit()
        return EntityOut(
            id=entity.id, project_id=entity.project_id, type_id=entity.type_id,
            label=entity.label, identifier=entity.identifier, description=entity.description,
        )


@router.get("/entities")
def list_entities(project_id: str | None = None) -> list[dict]:
    with SessionLocal() as session:
        query = select(EntityRow).order_by(EntityRow.label)
        if project_id:
            query = query.where(EntityRow.project_id == project_id)
        rows = session.scalars(query).all()
        return [{"id": e.id, "project_id": e.project_id, "type_id": e.type_id, "label": e.label, "identifier": e.identifier, "description": e.description} for e in rows]


@router.get("/entities/{entity_id}/context")
def entity_context(entity_id: str) -> dict:
    with SessionLocal() as session:
        entity = session.get(EntityRow, entity_id)
        if not entity:
            raise HTTPException(404, detail={"code": "ENTITY_NOT_FOUND", "message": "Entity not found"})
        claims = session.scalars(select(ClaimRow).where(ClaimRow.entity_id == entity_id).order_by(ClaimRow.created_at)).all()
        source_ids = {c.source_id for c in claims}
        sources = {s.id: s for s in session.scalars(select(SourceRow).where(SourceRow.id.in_(source_ids))).all()} if source_ids else {}
        return {
            "entity": {"id": entity.id, "project_id": entity.project_id, "type_id": entity.type_id, "label": entity.label, "identifier": entity.identifier, "description": entity.description},
            "relationships": [],
            "claims": [{
                "id": c.id, "project_id": c.project_id, "entity_id": c.entity_id,
                "predicate_id": c.predicate_id, "value_raw": c.value_raw, "unit_raw": c.unit_raw,
                "valid_time": c.valid_time, "claim_origin": c.claim_origin, "review_status": c.review_status,
                "source": source_list_item(session, sources[c.source_id]) if c.source_id in sources else None,
                "locator": json.loads(c.locator_json),
            } for c in claims],
        }
