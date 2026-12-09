import json
from datetime import datetime, timezone
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Experiment, BenchmarkRun
from app.core.config import SUPPORTED_REPETITIONS
from app.database.schemas import ExperimentCreate, ExperimentResponse
from app.core.jobs import start_experiment_thread, is_active, summarize_runs
from app.core.runner import validate_config
from app.core.system_info import get_system_info

router = APIRouter(prefix="/api/experiments", tags=["Experiments"])

@router.post("", response_model=List[Dict[str, Any]])
def create_experiments(payload: ExperimentCreate, db: Session = Depends(get_db)):
    """
    Creates one experiment record per selected language.
    """
    created_experiments = []
    sys_info = get_system_info()
    sys_snapshot = json.dumps(sys_info)

    if payload.repetitions not in SUPPORTED_REPETITIONS:
        raise HTTPException(status_code=422, detail=f"repetitions must be one of {SUPPORTED_REPETITIONS}")
    for lang in payload.languages:
        try:
            validate_config(lang, payload.workload, payload.deployment, payload.optimization, payload.concurrency)
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e))
    for lang in payload.languages:
        exp = Experiment(
            workload=payload.workload,
            language=lang,
            deployment=payload.deployment,
            optimization=payload.optimization,
            concurrency=payload.concurrency,
            repetitions=payload.repetitions,
            status="PENDING",
            system_info_snapshot=sys_snapshot,
            created_at=datetime.now(timezone.utc)
        )
        db.add(exp)
        db.flush()
        created_experiments.append({
            "id": exp.id,
            "workload": exp.workload,
            "language": exp.language,
            "deployment": exp.deployment,
            "optimization": exp.optimization,
            "concurrency": exp.concurrency,
            "repetitions": exp.repetitions,
            "status": exp.status,
            "created_at": exp.created_at.isoformat()
        })

    db.commit()
    return created_experiments

@router.get("", response_model=List[Dict[str, Any]])
def list_experiments(db: Session = Depends(get_db)):
    exps = db.query(Experiment).order_by(Experiment.created_at.desc()).all()
    results = []
    for exp in exps:
        results.append({
            "id": exp.id,
            "workload": exp.workload,
            "language": exp.language,
            "deployment": exp.deployment,
            "optimization": exp.optimization,
            "concurrency": exp.concurrency,
            "repetitions": exp.repetitions,
            "status": exp.status,
            "created_at": exp.created_at.isoformat() if exp.created_at else "",
            "runs_count": len(exp.runs),
            "stage": exp.stage,
            "completed_runs": exp.completed_runs,
        })
    return results

@router.get("/{experiment_id}", response_model=Dict[str, Any])
def get_experiment(experiment_id: int, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    runs_data = []
    for run in exp.runs:
        runs_data.append({
            "id": run.id,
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
        "id": exp.id,
        "workload": exp.workload,
        "language": exp.language,
        "deployment": exp.deployment,
        "optimization": exp.optimization,
        "concurrency": exp.concurrency,
        "repetitions": exp.repetitions,
        "status": exp.status,
        "stage": exp.stage,
        "completed_runs": exp.completed_runs,
        "error_message": exp.error_message,
        "summary": summarize_runs(exp.runs),
        "system_info_snapshot": json.loads(exp.system_info_snapshot) if exp.system_info_snapshot else None,
        "created_at": exp.created_at.isoformat() if exp.created_at else "",
        "runs": runs_data
    }

@router.post("/{experiment_id}/run", response_model=Dict[str, Any])
def run_experiment(experiment_id: int, db: Session = Depends(get_db)):
    """
    Starts the experiment in a background thread and returns immediately.
    Poll GET /api/experiments/{id} for the real stage (PREPARING, EXECUTING,
    COLLECTING, SAVING, ANALYZING, DONE) and completed_runs.
    Experiments are executed one at a time so measurements do not disturb each other.
    """
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    if exp.runs and exp.status not in ("PENDING",):
        raise HTTPException(status_code=409, detail="Experiment already executed; create a new experiment to re-run.")
    started = start_experiment_thread(exp.id)
    return {"experiment_id": exp.id, "language": exp.language, "workload": exp.workload,
            "status": "RUNNING", "started": started}
