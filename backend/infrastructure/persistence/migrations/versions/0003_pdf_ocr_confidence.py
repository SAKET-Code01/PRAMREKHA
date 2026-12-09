"""Store raw OCR engine score summary for PDF page artifacts.

Revision ID: 0003_pdf_ocr_confidence
Revises: 0002_entity_aliases
"""
from alembic import op
from sqlalchemy import Float, Column, inspect

revision = "0003_pdf_ocr_confidence"
down_revision = "0002_entity_aliases"
branch_labels = None
depends_on = None


def upgrade():
    columns = {column["name"] for column in inspect(op.get_bind()).get_columns("source_page_artifacts")}
    if "ocr_confidence_mean" not in columns:
        op.add_column("source_page_artifacts", Column("ocr_confidence_mean", Float, nullable=True))


def downgrade():
    columns = {column["name"] for column in inspect(op.get_bind()).get_columns("source_page_artifacts")}
    if "ocr_confidence_mean" in columns:
        op.drop_column("source_page_artifacts", "ocr_confidence_mean")
