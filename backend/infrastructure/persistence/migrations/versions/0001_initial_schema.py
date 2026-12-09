"""Create the initial PRAMREKHA schema.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
from backend.infrastructure.persistence.database import Base
from backend.infrastructure.persistence import models  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade():
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
