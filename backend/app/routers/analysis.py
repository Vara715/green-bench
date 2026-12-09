import numpy as np
from typing import Dict, Any, List
from typing import Optional
from scipy import stats as sps
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.connection import get_db
from app.database.models import Experiment, BenchmarkRun
from app.core.filters import apply_source_filter

router = APIRouter(prefix="/api/statistics", tags=["Analysis"])

def safe_pearson(x: List[float], y: List[float]) -> float:
    if len(x) < 3 or len(y) < 3:
        return 0.0
    arr_x = np.array(x, dtype=float)
    arr_y = np.array(y, dtype=float)
    std_x = np.std(arr_x)
    std_y = np.std(arr_y)
    if std_x == 0 or std_y == 0:
        return 0.0
    r = np.corrcoef(arr_x, arr_y)[0, 1]
    return round(float(r), 4)

def pearson_details(x, y) -> Dict[str, Any]:
    """Pearson r with the two-sided p-value of scipy.stats.pearsonr (H0: r = 0) and n.
    Observations are treated as independent, which repeated runs of the same configuration are not,
    so p-values are exploratory only."""
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return {"r": None, "p_value": None, "n": len(x)}
    r, p = sps.pearsonr(x, y)
    return {"r": round(float(r), 4), "p_value": float(f"{p:.3g}"), "n": len(x)}

@router.get("", response_model=Dict[str, Any])
def get_energy_statistics(data_source: Optional[str] = Query(None), workload: Optional[str] = Query(None), db: Session = Depends(get_db)):
    # All successful runs with positive energy
    q = (
        db.query(BenchmarkRun, Experiment)
        .join(Experiment, BenchmarkRun.experiment_id == Experiment.id)
        .filter(
            BenchmarkRun.status == "SUCCESS",
            BenchmarkRun.energy_joules.isnot(None),
            BenchmarkRun.energy_joules > 0
        )
    )
    if workload:
        q = q.filter(Experiment.workload == workload)
    rows = apply_source_filter(q, data_source).order_by(BenchmarkRun.id).all()

    if not rows:
        return {
            "sample_count": 0,
            "overall_energy": {"mean": 0.0, "min": 0.0, "max": 0.0, "std_dev": 0.0},
            "data_source": (data_source or "ALL").upper(),
            "efficiency_note": None,
            "correlations": {},
            "efficiency_by_language": [],
            "energy_vs_execution_time": [],
            "cpu_vs_energy": [],
            "memory_vs_energy": [],
            "throughput_vs_energy": [],
            "correlation_details": {},
            "workload": workload,
            "data_source": (data_source or "ALL").upper(),
            "research_disclaimer": "No runs with measured or demo energy values in this view. Hardware energy measurement unavailable on this system."
        }

    energies = [float(r[0].energy_joules) for r in rows]
    times = [float(r[0].execution_time_ms) for r in rows]
    cpus = [float(r[0].cpu_percent) for r in rows]
    mems = [float(r[0].memory_mb) for r in rows]
    tputs = [float(r[0].throughput) for r in rows]

    mean_e = round(float(np.mean(energies)), 3)
    min_e = round(float(np.min(energies)), 3)
    max_e = round(float(np.max(energies)), 3)
    std_e = round(float(np.std(energies, ddof=1)), 3) if len(energies) > 1 else 0.0

    # Pearson correlations
    corr_time = safe_pearson(energies, times)
    corr_cpu = safe_pearson(energies, cpus)
    corr_mem = safe_pearson(energies, mems)
    corr_tput = safe_pearson(energies, tputs)
    details = {
        "energy_vs_execution_time": pearson_details(energies, times),
        "energy_vs_cpu_utilization": pearson_details(energies, cpus),
        "energy_vs_memory_usage": pearson_details(energies, mems),
        "energy_vs_throughput": pearson_details(energies, tputs),
    }

    # Efficiency by Language
    lang_eff_dict = {}
    for run, exp in rows:
        lang = exp.language
        if lang not in lang_eff_dict:
            lang_eff_dict[lang] = {"energies": [], "tputs": [], "times": []}
        lang_eff_dict[lang]["energies"].append(run.energy_joules)
        lang_eff_dict[lang]["tputs"].append(run.throughput)
        lang_eff_dict[lang]["times"].append(run.execution_time_ms)

    efficiency_list = []
    for lang, metrics in (lang_eff_dict.items() if workload else []):
        avg_e = np.mean(metrics["energies"])
        avg_tput = np.mean(metrics["tputs"])
        avg_t = np.mean(metrics["times"])
        eff = round(float(avg_tput / avg_e), 2) if avg_e > 0 else 0.0
        efficiency_list.append({
            "language": lang,
            "average_energy_joules": round(float(avg_e), 3),
            "average_throughput": round(float(avg_tput), 2),
            "average_time_ms": round(float(avg_t), 2),
            "energy_efficiency": eff,
            "sample_count": len(metrics["energies"])
        })

    # Scatter points for visualizations (capped at 60 points for responsive rendering)
    step = max(1, len(rows) // 150)
    scatter_sample = rows[::step]
    energy_vs_time = [
        {"id": run.id, "language": exp.language, "workload": exp.workload, "x": run.execution_time_ms, "y": run.energy_joules}
        for run, exp in scatter_sample
    ]
    cpu_vs_energy = [
        {"id": run.id, "language": exp.language, "workload": exp.workload, "x": run.cpu_percent, "y": run.energy_joules}
        for run, exp in scatter_sample
    ]
    memory_vs_energy = [
        {"id": run.id, "language": exp.language, "workload": exp.workload, "x": run.memory_mb, "y": run.energy_joules}
        for run, exp in scatter_sample
    ]
    throughput_vs_energy = [
        {"id": run.id, "language": exp.language, "workload": exp.workload, "x": run.throughput, "y": run.energy_joules}
        for run, exp in scatter_sample
    ]

    return {
        "sample_count": len(rows),
        "overall_energy": {
            "mean": mean_e,
            "min": min_e,
            "max": max_e,
            "std_dev": std_e
        },
        "data_source": (data_source or "ALL").upper(),
        "workload": workload,
        "efficiency_note": None if workload else "Energy efficiency (throughput / energy) is only meaningful within one workload, because throughput units differ (MB/s vs operations/s). Select a workload.",
        "correlation_details": details,
        "correlations": {
            "energy_vs_execution_time": corr_time,
            "energy_vs_cpu_utilization": corr_cpu,
            "energy_vs_memory_usage": corr_mem,
            "energy_vs_throughput": corr_tput
        },
        "efficiency_by_language": efficiency_list,
        "energy_vs_execution_time": energy_vs_time,
        "cpu_vs_energy": cpu_vs_energy,
        "memory_vs_energy": memory_vs_energy,
        "throughput_vs_energy": throughput_vs_energy,
        "research_disclaimer": "Pearson correlation quantifies linear association only; it does not establish causation, and results pool different workloads and languages, so they do not show that any language is generally more energy efficient. p-values assume independent observations (repeated runs are not) and are exploratory only."
    }
