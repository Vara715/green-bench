from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, func

from app.database.connection import get_db
from app.database.models import Experiment, BenchmarkRun
from app.core.filters import apply_source_filter

router = APIRouter(prefix="/api/results", tags=["Results"])

@router.get("", response_model=Dict[str, Any])
def get_results(
    db: Session = Depends(get_db),
    language: Optional[str] = Query(None),
    workload: Optional[str] = Query(None),
    deployment: Optional[str] = Query(None),
    optimization: Optional[str] = Query(None),
    concurrency: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    data_source: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    limit: int = Query(50, ge=1, le=200),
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
    if optimization:
        query = query.filter(Experiment.optimization == optimization)
    if concurrency:
        query = query.filter(Experiment.concurrency == concurrency)
    if status:
        query = query.filter(BenchmarkRun.status == status)
    if data_source:
        query = query.filter(BenchmarkRun.data_source == data_source)

    if search:
        s = f"%{search.strip().lower()}%"
        query = query.filter(
            (func.lower(Experiment.workload).like(s)) |
            (func.lower(Experiment.language).like(s)) |
            (func.lower(BenchmarkRun.data_source).like(s))
        )

    total_count = query.count()

    # Sorting
    sort_column_map = {
        "created_at": BenchmarkRun.created_at,
        "execution_time_ms": BenchmarkRun.execution_time_ms,
        "energy_joules": BenchmarkRun.energy_joules,
        "cpu_percent": BenchmarkRun.cpu_percent,
        "memory_mb": BenchmarkRun.memory_mb,
        "throughput": BenchmarkRun.throughput,
        "workload": Experiment.workload,
        "language": Experiment.language,
        "status": BenchmarkRun.status,
    }

    col = sort_column_map.get(sort_by, BenchmarkRun.created_at)
    order_func = desc if sort_order.lower() == "desc" else asc
    query = query.order_by(order_func(col))

    rows = query.offset(offset).limit(limit).all()

    items = []
    for run, exp in rows:
        items.append({
            "run_id": run.id,
            "experiment_id": exp.id,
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
            "status": run.status,
            "error_message": run.error_message,
            "created_at": run.created_at.isoformat() if run.created_at else ""
        })

    return {
        "total": total_count,
        "limit": limit,
        "offset": offset,
        "items": items
    }

@router.get("/compare", response_model=Dict[str, Any])
def compare_languages(
    db: Session = Depends(get_db),
    workload: Optional[str] = Query(None),
    languages: Optional[List[str]] = Query(None),
    deployment: Optional[str] = Query("Native"),
    optimization: Optional[str] = Query("Default"),
    concurrency: Optional[int] = Query(1),
    data_source: Optional[str] = Query(None)
):
    query = (
        db.query(
            Experiment.language,
            func.avg(BenchmarkRun.execution_time_ms).label("avg_time"),
            func.avg(BenchmarkRun.energy_joules).label("avg_energy"),
            func.avg(BenchmarkRun.cpu_percent).label("avg_cpu"),
            func.avg(BenchmarkRun.memory_mb).label("avg_mem"),
            func.avg(BenchmarkRun.throughput).label("avg_tput"),
            func.count(BenchmarkRun.id).label("sample_size"),
            func.count(BenchmarkRun.energy_joules).label("energy_samples"),
            func.min(BenchmarkRun.execution_time_ms).label("min_time"),
            func.max(BenchmarkRun.execution_time_ms).label("max_time")
        )
        .join(BenchmarkRun, Experiment.id == BenchmarkRun.experiment_id)
        .filter(BenchmarkRun.status == "SUCCESS")
    )
    query = apply_source_filter(query, data_source)

    if workload:
        query = query.filter(Experiment.workload == workload)
    if languages:
        query = query.filter(Experiment.language.in_(languages))
    if deployment:
        query = query.filter(Experiment.deployment == deployment)
    if optimization:
        query = query.filter(Experiment.optimization == optimization)
    if concurrency:
        query = query.filter(Experiment.concurrency == concurrency)

    rows = query.group_by(Experiment.language).all()

    comparison_data = []
    for row in rows:
        lang, atime, aenergy, acpu, amem, atput, samples, energy_samples, min_time, max_time = row
        energy_val = round(float(aenergy), 3) if aenergy is not None else None
        tput_val = round(float(atput), 2) if atput else 0.0

        # Energy Efficiency = Throughput / Energy
        efficiency = None
        if energy_val and energy_val > 0:
            efficiency = round(tput_val / energy_val, 2)

        comparison_data.append({
            "language": lang,
            "execution_time_ms": round(float(atime), 2) if atime else 0.0,
            "energy_joules": energy_val,
            "cpu_percent": round(float(acpu), 1) if acpu else 0.0,
            "memory_mb": round(float(amem), 1) if amem else 0.0,
            "throughput": tput_val,
            "energy_efficiency": efficiency,
            "sample_size": samples,
            "energy_sample_size": energy_samples,
            "min_time_ms": round(float(min_time), 2) if min_time is not None else None,
            "max_time_ms": round(float(max_time), 2) if max_time is not None else None
        })

    return {
        "workload": workload or "All Workloads",
        "deployment": deployment,
        "optimization": optimization,
        "concurrency": concurrency,
        "data_source": (data_source or "ALL").upper(),
        "comparison": comparison_data
    }
