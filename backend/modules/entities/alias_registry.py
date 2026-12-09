"""Persistence helpers for explicit, auditable entity aliases."""
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.infrastructure.persistence.models import EntityAliasRow


def register_alias(
    session: Session, *, project_id: str, entity_id: str, alias: str,
    state: str = "candidate", evidence: str | None = None,
    actor_id: str = "local-demo-user",
) -> EntityAliasRow:
    """Append an alias record. This never merges entities or changes claims."""
    normalized = alias.strip()
    if not normalized:
        raise ValueError("alias must not be empty")
    if state not in {"candidate", "confirmed", "rejected", "ambiguous"}:
        raise ValueError("invalid alias state")
    row = EntityAliasRow(
        id=str(uuid4()), project_id=project_id, entity_id=entity_id,
        alias=normalized, alias_key=normalized.casefold(), state=state,
        evidence=evidence, actor_id=actor_id,
        created_at=datetime.now(timezone.utc),
    )
    session.add(row)
    session.flush()
    return row


def find_aliases(session: Session, *, project_id: str, alias: str) -> list[EntityAliasRow]:
    key = alias.strip().casefold()
    if not key:
        return []
    return list(session.scalars(select(EntityAliasRow).where(
        EntityAliasRow.project_id == project_id,
        EntityAliasRow.alias_key == key,
        EntityAliasRow.state == "confirmed",
    )))
