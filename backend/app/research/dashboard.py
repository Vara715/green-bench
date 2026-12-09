"""Matched dashboard data and optional measured-pilot runtime estimates."""

from collections import defaultdict
from statistics import median
from app.database.models import BenchmarkRun, Experiment
from app.research.dataset import verified


def pilot_estimate(db, configs, reps, warmups, cooldown, host_id, software_sha256):
    required = {c["fingerprint"] for c in configs if c["applicable"]}
    durations = defaultdict(list)
    for run, e in (
        db.query(BenchmarkRun, Experiment)
        .join(Experiment)
        .filter(
            BenchmarkRun.data_source == "REAL",
            BenchmarkRun.status.in_(["SUCCESS", "PARTIAL"]),
        )
    ):
        if (
            run.research
            and run.research.get("checksum_valid")
            and run.research.get("host_id") == host_id
            and run.research.get("software_sha256") == software_sha256
            and e.treatment
            and run.execution_time_ms
        ):
            durations[e.treatment["fingerprint"]].append(run.execution_time_ms / 1000)
    if not required or not required <= durations.keys():
        return None
    return sum(
        (reps + warmups) * median(durations[k]) + reps * cooldown for k in required
    )


def dashboard_plots(rows, workload, size, optimization, workers):
    selected = [
        r
        for r in rows
        if verified(r)
        and r["workload"] == workload
        and r["size"] == size
        and r["optimization"] == optimization
        and r["concurrency"] == workers
    ]
    groups = defaultdict(list)
    for r in selected:
        groups[(r["language"], r["deployment"])].append(r)
    cells = []
    for (lang, deploy), g in groups.items():
        cell = dict(
            language=lang, deployment=deploy, n=len(g), label=f"{lang} · {deploy}"
        )
        for k in ("adjusted_energy_joules", "execution_time_ms", "energy_efficiency"):
            values = [
                r[k]
                for r in g
                if r.get(k) is not None and (k != "adjusted_energy_joules" or r[k] > 0)
            ]
            cell[k] = median(values) if values else None
        cells.append(cell)
    return dict(
        cells=cells,
        scatter=[
            {
                "execution_time_ms": r["execution_time_ms"],
                "adjusted_energy_joules": r["adjusted_energy_joules"],
            }
            for r in selected
            if (r.get("adjusted_energy_joules") or 0) > 0
        ],
    )
