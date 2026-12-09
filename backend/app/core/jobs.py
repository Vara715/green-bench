"""Background experiment execution with real, persisted progress."""
import threading
from datetime import datetime, timezone

import numpy as np

from app.database.connection import SessionLocal
from app.database.models import Experiment, BenchmarkRun
from app.core.runner import prepare_command, execute_single_run, ToolchainUnavailable
from app.ml.predictor import predictor

# Only one benchmark at a time: concurrent runs would disturb each other's timing/energy.
_RUN_LOCK = threading.Lock()
_ACTIVE = set()
_ACTIVE_GUARD = threading.Lock()


def is_active(exp_id: int) -> bool:
    with _ACTIVE_GUARD:
        return exp_id in _ACTIVE


def start_experiment_thread(exp_id: int) -> bool:
    with _ACTIVE_GUARD:
        if exp_id in _ACTIVE:
            return False
        _ACTIVE.add(exp_id)
    t = threading.Thread(target=_run, args=(exp_id,), daemon=True, name=f"experiment-{exp_id}")
    t.start()
    return True


def _set(db, exp, **fields):
    for k, v in fields.items():
        setattr(exp, k, v)
    db.commit()


def _run(exp_id: int):
    db = SessionLocal()
    try:
        exp = db.get(Experiment, exp_id)
        if exp is None:
            return
        # Waiting in the queue (another experiment may be executing)
        _set(db, exp, status="RUNNING", stage="QUEUED", completed_runs=0, error_message=None)
        with _RUN_LOCK:
            _execute(db, exp)
    except Exception as e:  # last-resort guard: never leave an experiment stuck in RUNNING
        db.rollback()
        exp = db.get(Experiment, exp_id)
        if exp is not None:
            _set(db, exp, status="FAILED", stage="DONE", error_message=f"Internal error: {e}"[:500])
    finally:
        db.close()
        with _ACTIVE_GUARD:
            _ACTIVE.discard(exp_id)


def _add_run(db, exp, res):
    db.add(BenchmarkRun(
        experiment_id=exp.id,
        run_number=res["run_number"],
        execution_time_ms=res["execution_time_ms"],
        energy_joules=res["energy_joules"],
        energy_available=res["energy_available"],
        data_source=res["data_source"],
        cpu_percent=res["cpu_percent"],
        memory_mb=res["memory_mb"],
        throughput=res["throughput"],
        status=res["status"],
        error_message=res["error_message"],
        created_at=datetime.now(timezone.utc),
    ))


def _execute(db, exp: Experiment):
    _set(db, exp, stage="PREPARING")
    try:
        cmd = prepare_command(exp.language, exp.workload, exp.deployment, exp.optimization, exp.concurrency)
    except ToolchainUnavailable as e:
        # One informative row instead of N zero-valued rows
        _add_run(db, exp, {
            "run_number": 1, "status": "UNAVAILABLE", "error_message": str(e), "execution_time_ms": 0.0,
            "energy_joules": None, "energy_available": False, "data_source": "UNAVAILABLE",
            "cpu_percent": 0.0, "memory_mb": 0.0, "throughput": 0.0,
        })
        _set(db, exp, status="UNAVAILABLE", stage="DONE", error_message=str(e))
        return
    except Exception as e:
        _add_run(db, exp, {
            "run_number": 1, "status": "FAILED", "error_message": str(e), "execution_time_ms": 0.0,
            "energy_joules": None, "energy_available": False, "data_source": "UNAVAILABLE",
            "cpu_percent": 0.0, "memory_mb": 0.0, "throughput": 0.0,
        })
        _set(db, exp, status="FAILED", stage="DONE", error_message=str(e)[:500])
        return

    statuses = []
    for rep in range(1, exp.repetitions + 1):
        _set(db, exp, stage="EXECUTING")
        res = execute_single_run(cmd, rep, is_docker=(exp.deployment == "Docker"),
                                 on_stage=lambda s: _set(db, exp, stage=s))
        _set(db, exp, stage="SAVING")
        _add_run(db, exp, res)
        statuses.append(res["status"])
        _set(db, exp, completed_runs=rep)

    ok = statuses.count("SUCCESS")
    status = "SUCCESS" if ok == len(statuses) else ("PARTIAL" if ok else "FAILED")

    _set(db, exp, stage="ANALYZING")
    try:
        predictor.train(db, source=None)  # refresh baseline model with the new observations
    except Exception:
        pass
    _set(db, exp, status=status, stage="DONE")


def summarize_runs(runs):
    """Descriptive statistics over the successful repetitions of one experiment."""
    ok = [r for r in runs if r.status == "SUCCESS"]

    def stats(vals):
        vals = [v for v in vals if v is not None]
        if not vals:
            return None
        arr = np.array(vals, dtype=float)
        return {
            "mean": round(float(arr.mean()), 3),
            "std": round(float(arr.std(ddof=1)), 3) if len(arr) > 1 else None,
            "min": round(float(arr.min()), 3),
            "max": round(float(arr.max()), 3),
        }

    return {
        "successful_runs": len(ok),
        "execution_time_ms": stats([r.execution_time_ms for r in ok]),
        "energy_joules": stats([r.energy_joules for r in ok]),
        "cpu_percent": stats([r.cpu_percent for r in ok]),
        "memory_mb": stats([r.memory_mb for r in ok]),
        "throughput": stats([r.throughput for r in ok]),
    }
