import io
import csv
import json
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.database.connection import get_db
from app.database.models import Experiment, BenchmarkRun

router = APIRouter(prefix="/api/dataset", tags=["Dataset"])

@router.get("", response_model=Dict[str, Any])
def get_dataset(
    db: Session = Depends(get_db),
    language: Optional[str] = Query(None),
    workload: Optional[str] = Query(None),
    deployment: Optional[str] = Query(None),
    data_source: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    query = (
        db.query(BenchmarkRun, Experiment)
        .join(Experiment, BenchmarkRun.experiment_id == Experiment.id)
    )

    if language:
        query = query.filter(Experiment.language == language)
    if workload:
        query = query.filter(Experiment.workload == workload)
    if deployment:
        query = query.filter(Experiment.deployment == deployment)
    if data_source:
        query = query.filter(BenchmarkRun.data_source == data_source)

    total_records = query.count()
    rows = query.order_by(desc(BenchmarkRun.created_at)).offset(offset).limit(limit).all()

    records = []
    for run, exp in rows:
        records.append({
            "id": run.id,
            "timestamp": run.created_at.isoformat() if run.created_at else "",
            "workload": exp.workload,
            "language": exp.language,
            "deployment": exp.deployment,
            "optimization": exp.optimization,
            "concurrency": exp.concurrency,
            "run_number": run.run_number,
            "execution_time_ms": run.execution_time_ms,
            "energy_joules": run.energy_joules,
            "energy_available": run.energy_available,
            "data_source": run.data_source,
            "cpu_percent": run.cpu_percent,
            "memory_mb": run.memory_mb,
            "throughput": run.throughput,
            "status": run.status
        })

    return {
        "total": total_records,
        "limit": limit,
        "offset": offset,
        "items": records
    }

@router.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    rows = (
        db.query(BenchmarkRun, Experiment)
        .join(Experiment, BenchmarkRun.experiment_id == Experiment.id)
        .order_by(asc(BenchmarkRun.id))
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "run_id",
        "timestamp",
        "workload",
        "language",
        "deployment",
        "optimization",
        "concurrency",
        "run_number",
        "execution_time_ms",
        "energy_joules",
        "energy_available",
        "data_source",
        "cpu_percent",
        "memory_mb",
        "throughput",
        "status"
    ])

    for run, exp in rows:
        writer.writerow([
            run.id,
            run.created_at.isoformat() if run.created_at else "",
            exp.workload,
            exp.language,
            exp.deployment,
            exp.optimization,
            exp.concurrency,
            run.run_number,
            run.execution_time_ms,
            run.energy_joules if run.energy_joules is not None else "N/A",
            run.energy_available,
            run.data_source,
            run.cpu_percent,
            run.memory_mb,
            run.throughput,
            run.status
        ])

    csv_content = output.getvalue()
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=greenbench_dataset.csv"}
    )

@router.get("/export/json")
def export_json(db: Session = Depends(get_db)):
    rows = (
        db.query(BenchmarkRun, Experiment)
        .join(Experiment, BenchmarkRun.experiment_id == Experiment.id)
        .order_by(asc(BenchmarkRun.id))
        .all()
    )

    records = []
    for run, exp in rows:
        records.append({
            "run_id": run.id,
            "timestamp": run.created_at.isoformat() if run.created_at else "",
            "workload": exp.workload,
            "language": exp.language,
            "deployment": exp.deployment,
            "optimization": exp.optimization,
            "concurrency": exp.concurrency,
            "run_number": run.run_number,
            "execution_time_ms": run.execution_time_ms,
            "energy_joules": run.energy_joules,
            "energy_available": run.energy_available,
            "data_source": run.data_source,
            "cpu_percent": run.cpu_percent,
            "memory_mb": run.memory_mb,
            "throughput": run.throughput,
            "status": run.status
        })

    json_str = json.dumps(records, indent=2)
    return Response(
        content=json_str,
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=greenbench_dataset.json"}
    )
