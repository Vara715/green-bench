import numpy as np
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.connection import get_db
from app.database.models import Experiment, BenchmarkRun
from app.core.filters import apply_source_filter, DEMO

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


def _r(v, nd=2):
    return round(float(v), nd) if v is not None else None


@router.get("", response_model=Dict[str, Any])
def get_dashboard_data(
    data_source: Optional[str] = Query(None), db: Session = Depends(get_db)
):
    """Synthetic dashboard. Language charts share the reference sorting treatment."""
    src = lambda q: apply_source_filter(q, data_source)
    ok = BenchmarkRun.status == "SUCCESS"

    total_experiments = (
        src(db.query(func.count(func.distinct(BenchmarkRun.experiment_id)))).scalar()
        or 0
    )
    total_runs = src(db.query(func.count(BenchmarkRun.id))).scalar() or 0

    workloads_tested = (
        src(
            db.query(func.count(func.distinct(Experiment.workload)))
            .join(BenchmarkRun, BenchmarkRun.experiment_id == Experiment.id)
            .filter(ok)
        ).scalar()
        or 0
    )
    languages_tested = (
        src(
            db.query(func.count(func.distinct(Experiment.language)))
            .join(BenchmarkRun, BenchmarkRun.experiment_id == Experiment.id)
            .filter(ok)
        ).scalar()
        or 0
    )

    avg_time = src(
        db.query(func.avg(BenchmarkRun.execution_time_ms)).filter(ok)
    ).scalar()
    avg_energy = src(
        db.query(func.avg(BenchmarkRun.energy_joules)).filter(
            ok, BenchmarkRun.energy_joules.isnot(None), BenchmarkRun.energy_joules > 0
        )
    ).scalar()

    lang_stats = (
        src(
            db.query(
                Experiment.language,
                func.avg(BenchmarkRun.execution_time_ms),
                func.avg(BenchmarkRun.energy_joules),
                func.avg(BenchmarkRun.cpu_percent),
                func.avg(BenchmarkRun.memory_mb),
                func.avg(BenchmarkRun.throughput),
                func.count(BenchmarkRun.id),
                func.count(BenchmarkRun.energy_joules),
            )
            .join(BenchmarkRun, Experiment.id == BenchmarkRun.experiment_id)
            .filter(
                ok,
                Experiment.workload == "Sorting",
                Experiment.optimization == "Default",
                Experiment.deployment == "Native",
                Experiment.concurrency == 1,
            )
        )
        .group_by(Experiment.language)
        .all()
    )

    energy_by_language, execution_time_by_language, resource_utilization = [], [], []
    for lang, atime, aenergy, acpu, amem, atput, count, energy_count in lang_stats:
        # energy is None (not 0) when no measured energy exists for that language in this view
        energy_by_language.append(
            {
                "language": lang,
                "energy_joules": _r(aenergy) if energy_count else None,
                "run_count": count,
            }
        )
        execution_time_by_language.append(
            {"language": lang, "execution_time_ms": _r(atime), "run_count": count}
        )
        resource_utilization.append(
            {
                "language": lang,
                "cpu_percent": _r(acpu, 1),
                "memory_mb": _r(amem, 1),
                "throughput": _r(atput),
            }
        )

    scatter_rows = (
        src(
            db.query(
                BenchmarkRun.id,
                Experiment.language,
                Experiment.workload,
                BenchmarkRun.execution_time_ms,
                BenchmarkRun.energy_joules,
                BenchmarkRun.data_source,
            )
            .join(Experiment, BenchmarkRun.experiment_id == Experiment.id)
            .filter(
                ok,
                BenchmarkRun.energy_joules.isnot(None),
                BenchmarkRun.energy_joules > 0,
            )
        )
        .order_by(BenchmarkRun.id)
        .all()
    )
    step = max(
        1, len(scatter_rows) // 150
    )  # even sample across the whole table (not just the first rows)
    energy_vs_time = [
        {
            "id": r[0],
            "language": r[1],
            "workload": r[2],
            "execution_time_ms": _r(r[3]),
            "energy_joules": _r(r[4]),
            "data_source": r[5],
        }
        for r in scatter_rows[::step]
    ]

    recent_ids = [
        row[0]
        for row in src(
            db.query(
                BenchmarkRun.experiment_id, func.max(BenchmarkRun.created_at).label("t")
            )
        )
        .group_by(BenchmarkRun.experiment_id)
        .order_by(func.max(BenchmarkRun.created_at).desc())
        .limit(8)
        .all()
    ]
    recent_list = []
    for exp in (
        db.query(Experiment).filter(Experiment.id.in_(recent_ids)).all()
        if recent_ids
        else []
    ):
        runs = [r for r in exp.runs if r.status == "SUCCESS"]
        energies = [r.energy_joules for r in runs if r.energy_joules is not None]
        recent_list.append(
            {
                "id": exp.id,
                "workload": exp.workload,
                "language": exp.language,
                "deployment": exp.deployment,
                "optimization": exp.optimization,
                "concurrency": exp.concurrency,
                "repetitions": exp.repetitions,
                "status": exp.status,
                "created_at": exp.created_at.isoformat() if exp.created_at else "",
                "avg_time_ms": _r(np.mean([r.execution_time_ms for r in runs]))
                if runs
                else 0.0,
                "avg_energy_joules": _r(np.mean(energies)) if energies else None,
                "runs_count": len(exp.runs),
                "data_source": exp.runs[0].data_source if exp.runs else None,
            }
        )
    recent_list.sort(key=lambda e: e["created_at"], reverse=True)
    recent_list = recent_list[:6]

    demo_runs = (
        db.query(func.count(BenchmarkRun.id))
        .filter(BenchmarkRun.data_source == DEMO)
        .scalar()
        or 0
    )
    live_runs = (
        db.query(func.count(BenchmarkRun.id))
        .filter(BenchmarkRun.data_source != DEMO)
        .scalar()
        or 0
    )

    return {
        "data_source_filter": (data_source or "ALL").upper(),
        "source_counts": {"demo_runs": demo_runs, "live_runs": live_runs},
        "total_experiments": total_experiments,
        "total_runs": total_runs,
        "workloads_tested": workloads_tested,
        "languages_tested": languages_tested,
        "average_energy_joules": _r(avg_energy) if avg_energy else None,
        "average_execution_time_ms": _r(avg_time) or 0.0,
        "energy_by_language": energy_by_language,
        "execution_time_by_language": execution_time_by_language,
        "energy_vs_time": energy_vs_time,
        "resource_utilization": resource_utilization,
        "recent_experiments": recent_list,
    }
