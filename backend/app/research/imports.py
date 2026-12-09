"""Bounded import of external trial data. Imported rows cannot enter the trial scheduler."""

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.dialects.sqlite import insert
from app.database.models import ImportBatch
from app.research.design import Strict, fingerprint


class ImportedRow(BaseModel):
    # Discard paths, executable instructions, nested artifacts and arbitrary metadata.
    model_config = ConfigDict(extra="ignore", allow_inf_nan=False, str_max_length=160)
    language: str
    workload: str
    deployment: str
    optimization: str
    concurrency: int = Field(ge=1, le=256)
    size: str | None = None
    repetition: int | None = None
    status: str
    source: str | None = None
    timestamp: str | None = None
    input_identifier: str | None = None
    output_checksum: str | None = None
    checksum_valid: bool | None = None
    execution_time_ms: float | None = Field(None, ge=0)
    raw_energy_joules: float | None = Field(None, ge=0)
    adjusted_energy_joules: float | None = None
    cpu_percent: float | None = Field(None, ge=0)
    memory_mb: float | None = Field(None, ge=0)
    throughput: float | None = Field(None, ge=0)
    throughput_unit: str | None = None


class ImportRequest(Strict):
    name: str = Field(min_length=1, max_length=120)
    records: list[ImportedRow] = Field(min_length=1, max_length=50000)


def ingest(db, req):
    rows = [r.model_dump() for r in req.records]
    digest = fingerprint(rows)
    saved = db.execute(
        insert(ImportBatch)
        .values(digest=digest, name=req.name, records=rows)
        .on_conflict_do_nothing(index_elements=["digest"])
    )
    db.commit()
    return dict(
        id=digest, count=len(rows), created=bool(saved.rowcount), source="IMPORTED"
    )


def imported(db):
    for batch in db.query(ImportBatch):
        for i, r in enumerate(batch.records, 1):
            yield dict(
                r,
                import_id=batch.digest,
                import_name=batch.name,
                scheduled_order=i,
                source="IMPORTED",
                reported_source=r["source"],
                reported_checksum_valid=r["checksum_valid"],
                checksum_valid=None,
            )
