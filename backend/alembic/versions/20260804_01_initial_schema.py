"""Create MetricFlow's local-first schema.

Revision ID: 20260804_01
Revises:
Create Date: 2026-08-04
"""

from alembic import op
import sqlalchemy as sa

revision = "20260804_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(), nullable=True, unique=True),
        sa.Column("password", sa.String(), nullable=True),
        sa.Column("display_name", sa.String(), nullable=True),
    )
    op.create_table(
        "reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("filename", sa.String(), nullable=False),
        sa.Column("file_type", sa.String(), nullable=False),
        sa.Column("file_size", sa.String(), nullable=False),
        sa.Column("total_records", sa.Integer(), nullable=True),
        sa.Column("valid_records", sa.Integer(), nullable=True),
        sa.Column("duplicates_removed", sa.Integer(), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("original_path", sa.String(), nullable=True),
        sa.Column("processed_path", sa.String(), nullable=True),
        sa.Column("preprocessing_config", sa.JSON(), nullable=True),
        sa.Column("preprocessing_audit_log", sa.JSON(), nullable=True),
        sa.Column("processing_status", sa.String(), nullable=True),
        sa.Column("error_message", sa.String(), nullable=True),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("reports")
    op.drop_table("user")
