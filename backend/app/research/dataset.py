"""One record per scheduled cell/repetition, pointing to its latest attempt."""

from collections import Counter
from typing import Literal
from app.database.models import BenchmarkRun, Experiment, Trial
from app.research.design import Strict


class Selection(Strict):
    campaign_id: str
    workload: str | None = None
    size: Literal["small", "standard", "large"] | None = None
    host_id: str | None = None
    target: Literal["adjusted_energy_joules", "raw_energy_joules"] = (
        "adjusted_energy_joules"
    )


def records(db, selection):
    from app.research.controller import get

    c = get(db, selection.campaign_id)
    q = (
        db.query(Trial, Experiment, BenchmarkRun)
        .join(Experiment, Experiment.id == Trial.experiment_id)
        .outerjoin(BenchmarkRun, BenchmarkRun.id == Trial.run_id)
        .filter(Trial.campaign_id == c.id)
    )
    if selection.workload:
        q = q.filter(Experiment.workload == selection.workload)
    rows = []
    for trial, exp, run in q.order_by(Trial.position):
        cfg = exp.treatment
        metrics = (run.research or {}) if run else {}
        if selection.size and cfg["size"] != selection.size:
            continue
        if selection.host_id and metrics.get("host_id") != selection.host_id:
            continue
        row = dict(
            cfg,
            campaign_id=c.id,
            configuration_id=exp.id,
            trial_id=trial.id,
            run_id=trial.run_id,
            repetition=trial.repetition,
            scheduled_order=trial.position,
            status=trial.state,
            error=trial.reason,
            timestamp=run.created_at.isoformat() if run else None,
            source=run.data_source if run else None,
        )
        row.update(metrics)
        row.update(
            {
                k: v
                for k, v in metrics.get("output", {}).items()
                if k
                in {
                    "input_size",
                    "output_checksum",
                    "requested_workers",
                    "effective_workers",
                    "completed_work_units",
                    "work_unit_type",
                    "bytes_processed",
                }
            }
        )
        rows.append(row)
    return rows


def verified(row):
    return (
        row.get("source") == "REAL"
        and row["status"] in ("SUCCESS", "PARTIAL")
        and row.get("checksum_valid") is True
    )


def eligible(rows, target):
    return [
        r for r in rows if verified(r) and r.get(target) is not None and r[target] > 0
    ]


def coverage(rows):
    return dict(
        scheduled=len(rows),
        attempted=sum(r["run_id"] is not None for r in rows),
        verified=sum(bool(verified(r)) for r in rows),
        configurations=len({r["fingerprint"] for r in rows}),
        raw=len(eligible(rows, "raw_energy_joules")),
        adjusted=len(eligible(rows, "adjusted_energy_joules")),
        outcomes=dict(Counter(r["status"] for r in rows)),
        missing={
            k: sum(r.get(k) is None for r in rows)
            for k in (
                "execution_time_ms",
                "raw_energy_joules",
                "adjusted_energy_joules",
                "cpu_percent",
                "memory_mb",
                "throughput",
            )
        },
    )
