from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.infrastructure.persistence.database import Base
from backend.infrastructure.persistence.models import EntityRow, ProjectRow
from backend.modules.entities.alias_registry import find_aliases, register_alias


def test_alias_registry_records_and_resolves_confirmed_only(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'aliases.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(ProjectRow(id="p", name="Project"))
        session.flush()
        session.add(EntityRow(id="e", project_id="p", type_id="asset", label="Pump", identifier="P-1"))
        session.flush()
        register_alias(session, project_id="p", entity_id="e", alias=" Main Pump ")
        assert find_aliases(session, project_id="p", alias="main pump") == []
        confirmed = register_alias(session, project_id="p", entity_id="e", alias="Main Pump", state="confirmed", evidence="Reviewed")
        assert find_aliases(session, project_id="p", alias=" MAIN PUMP ") == [confirmed]
        assert session.query(EntityRow).count() == 1
        session.commit()
    engine.dispose()


def test_alias_rejects_blank_and_invalid_state():
    import pytest
    with pytest.raises(ValueError):
        register_alias(None, project_id="p", entity_id="e", alias="  ")
    with pytest.raises(ValueError):
        register_alias(None, project_id="p", entity_id="e", alias="x", state="merged")
