"""Add explicit entity alias registry.

Revision ID: 0002_entity_aliases
Revises: 0001_initial
"""
from alembic import op
from sqlalchemy import String, Text, DateTime, ForeignKey, Column, UniqueConstraint, inspect

revision = "0002_entity_aliases"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    # Some early installations were initialized with Base.metadata.create_all()
    # before Alembic was introduced. That metadata already included this table.
    # Adopt it into the migration history instead of failing on duplicate DDL.
    inspector = inspect(op.get_bind())
    if "entity_aliases" not in inspector.get_table_names():
        op.create_table(
        "entity_aliases",
        Column("id", String(36), primary_key=True),
        Column("project_id", String(36), ForeignKey("projects.id"), nullable=False),
        Column("entity_id", String(36), ForeignKey("entities.id"), nullable=False),
        Column("alias", String(200), nullable=False),
        Column("alias_key", String(200), nullable=False),
        Column("state", String(24), nullable=False, server_default="candidate"),
        Column("evidence", Text, nullable=True),
        Column("actor_id", String(100), nullable=False),
        Column("created_at", DateTime(timezone=True), nullable=False),
        UniqueConstraint("project_id", "entity_id", "alias_key", "state", name="uq_entity_alias_decision"),
        )
    indexes = {index["name"] for index in inspect(op.get_bind()).get_indexes("entity_aliases")}
    if "ix_entity_aliases_project_id" not in indexes:
        op.create_index("ix_entity_aliases_project_id", "entity_aliases", ["project_id"])
    if "ix_entity_aliases_entity_id" not in indexes:
        op.create_index("ix_entity_aliases_entity_id", "entity_aliases", ["entity_id"])


def downgrade():
    op.drop_index("ix_entity_aliases_entity_id", table_name="entity_aliases")
    op.drop_index("ix_entity_aliases_project_id", table_name="entity_aliases")
    op.drop_table("entity_aliases")
