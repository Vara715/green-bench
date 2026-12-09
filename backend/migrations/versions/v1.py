"""Adopt MVP tables and add research provenance, retaining legacy rows."""

from alembic import op
import sqlalchemy as sa
from app.database.models import Base

revision = "research_1"
down_revision = None
branch_labels = depends_on = None


def upgrade():
    bind = op.get_bind()
    existing = sa.inspect(bind).get_table_names()
    Base.metadata.create_all(
        bind,
        tables=[
            t
            for t in Base.metadata.sorted_tables
            if t.name
            in {
                "campaigns",
                "experiments",
                "scheduled_trials",
                "benchmark_runs",
                "calibrations",
                "research_artifacts",
            }
        ],
    )
    if "experiments" in existing:
        op.add_column(
            "experiments", sa.Column("campaign_id", sa.String(), nullable=True)
        )
        op.add_column("experiments", sa.Column("treatment", sa.JSON(), nullable=True))
        op.create_index("ix_experiments_campaign_id", "experiments", ["campaign_id"])
    if "benchmark_runs" in existing:
        with op.batch_alter_table("benchmark_runs") as batch:
            batch.add_column(sa.Column("research", sa.JSON(), nullable=True))
            for col in ("execution_time_ms", "cpu_percent", "memory_mb", "throughput"):
                batch.alter_column(col, existing_type=sa.Float(), nullable=True)


def downgrade():
    raise RuntimeError("Restore the pre-migration SQLite backup to return to the MVP.")
