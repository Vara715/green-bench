import json
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Experiment, BenchmarkRun
from app.database.schemas import ExperimentCreate
from app.research import controller
from app.research.design import Manifest
from app.core.runner import validate_config

router = APIRouter(prefix="/api/experiments", tags=["Experiments"])


@router.post("", response_model=List[Dict[str, Any]])
def create_experiments(payload: ExperimentCreate, db: Session = Depends(get_db)):
    """
    Creates one experiment record per selected language.
    """
    for lang in payload.languages:
        validate_config(
            lang,
            payload.workload,
            payload.deployment,
            payload.optimization,
            payload.concurrency,
        )
    m = Manifest(
        languages=payload.languages,
        workloads=[payload.workload],
        deployments=[payload.deployment],
        optimizations=[payload.optimization],
        concurrencies=[payload.concurrency],
        repetitions=payload.repetitions,
    )
    cid = controller.create(db, m)
    return [
        dict(
            id=e.id,
            language=e.language,
            workload=e.workload,
            status=e.status,
            campaign_id=cid,
            deployment=e.deployment,
            optimization=e.optimization,
            concurrency=e.concurrency,
            repetitions=e.repetitions,
            created_at=e.created_at.isoformat(),
        )
        for e in db.query(Experiment).filter_by(campaign_id=cid)
    ]


@router.get("", response_model=List[Dict[str, Any]])
def list_experiments(db: Session = Depends(get_db), data_source: str = "LIVE"):
    query = db.query(Experiment)
    if data_source == "LIVE":
        query = query.filter(Experiment.campaign_id.isnot(None))
    elif data_source in ("LEGACY", "DEMO DATA"):
        query = query.filter(
            Experiment.campaign_id.is_(None),
            Experiment.runs.any(BenchmarkRun.data_source == "DEMO DATA")
            if data_source == "DEMO DATA"
            else ~Experiment.runs.any(BenchmarkRun.data_source == "DEMO DATA"),
        )
    else:
        raise ValueError("Unknown experiment source")
    exps = query.order_by(Experiment.created_at.desc()).all()
    results = []
    for exp in exps:
        results.append(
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
                "runs_count": len(exp.runs),
                "stage": exp.stage,
                "completed_runs": exp.completed_runs,
            }
        )
    return results


@router.get("/{experiment_id}", response_model=Dict[str, Any])
def get_experiment(experiment_id: int, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    runs_data = []
    for run in exp.runs:
        runs_data.append(
            {
                "id": run.id,
                "research": run.research,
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
                "created_at": run.created_at.isoformat() if run.created_at else "",
            }
        )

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
        "summary": {"successful_runs": sum(r.status == "SUCCESS" for r in exp.runs)},
        "system_info_snapshot": json.loads(exp.system_info_snapshot)
        if exp.system_info_snapshot
        else None,
        "created_at": exp.created_at.isoformat() if exp.created_at else "",
        "runs": runs_data,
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
        raise HTTPException(
            status_code=409,
            detail="Experiment already executed; create a new experiment to re-run.",
        )
    if not exp.campaign_id:
        raise HTTPException(
            409, "Historical experiment. Create a versioned campaign to reproduce it."
        )
    campaign = controller.get(db, exp.campaign_id)
    if campaign.state == "READY":
        controller.action(db, campaign.id, "start")
    return {
        "experiment_id": exp.id,
        "campaign_id": campaign.id,
        "status": campaign.state,
    }
