"""Isolate imported observations from locally verified trials."""

from alembic import op
import sqlalchemy as sa

revision = "research_2"
down_revision = "research_1"
branch_labels = depends_on = None


def upgrade():
    op.create_table(
        "imported_datasets",
        sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("records", sa.JSON(), nullable=False),
    )


def downgrade():
    raise RuntimeError("Restore a backup to discard imported datasets.")
