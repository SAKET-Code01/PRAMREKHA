from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session

from backend.infrastructure.persistence.database import Base
from backend.infrastructure.persistence.models import EntityRow, ProjectRow


ROOT = Path(__file__).resolve().parents[1]


def migration_config(database_path: Path) -> Config:
    config = Config(str(ROOT / "alembic.ini"))
    url = f"sqlite:///{database_path.as_posix()}"
    config.set_main_option("sqlalchemy.url", url)
    return config


def test_fresh_database_upgrade_is_idempotent_and_downgrade_is_disposable(tmp_path, monkeypatch):
    database_path = tmp_path / "fresh.db"
    config = migration_config(database_path)
    monkeypatch.setenv("PRAMREKHA_DATABASE_URL", f"sqlite:///{database_path.as_posix()}")

    command.upgrade(config, "head")
    migrated_engine = create_engine(f"sqlite:///{database_path.as_posix()}")
    inspector = inspect(migrated_engine)
    assert "alembic_version" in inspector.get_table_names()
    assert inspector.get_columns("alembic_version")[0]["name"] == "version_num"
    assert set(inspector.get_table_names()) >= {
        "projects", "entities", "sources", "source_page_artifacts", "claims",
        "assessments", "activities", "reviews", "alembic_version",
    }

    command.upgrade(config, "head")
    command.downgrade(config, "base")
    assert "projects" not in inspect(migrated_engine).get_table_names()
    migrated_engine.dispose()


def test_existing_schema_upgrade_preserves_records_and_uses_environment_url(tmp_path, monkeypatch):
    database_path = tmp_path / "existing.db"
    wrong_target = tmp_path / "ini-default-must-not-be-used.db"
    database_url = f"sqlite:///{database_path.as_posix()}"
    monkeypatch.setenv("PRAMREKHA_DATABASE_URL", database_url)

    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(ProjectRow(id="migration-project", name="Preserve this project", description="existing"))
        session.flush()
        session.add(EntityRow(
            id="migration-entity", project_id="migration-project", type_id="industrial:Equipment",
            label="Pump", identifier="P-400", description="existing entity",
        ))
        session.commit()

    config = migration_config(wrong_target)
    command.upgrade(config, "head")
    command.upgrade(config, "head")

    with Session(engine) as session:
        assert session.scalar(select(ProjectRow.name).where(ProjectRow.id == "migration-project")) == "Preserve this project"
        assert session.scalar(select(EntityRow.identifier).where(EntityRow.id == "migration-entity")) == "P-400"
    assert "alembic_version" in inspect(engine).get_table_names()
    assert not wrong_target.exists()
    engine.dispose()
