import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.database.models import Experiment, BenchmarkRun

# Base characteristics for realistic empirical demo data
# Baseline values for Native, Default, Concurrency 1
WORKLOAD_PROFILES = {
    "Matrix Multiplication": {
        "Python": {"time_ms": 3200, "energy_j": 78.5, "cpu": 98.2, "mem_mb": 62.4, "tput": 16875.0},
        "Node.js": {"time_ms": 1150, "energy_j": 28.2, "cpu": 95.0, "mem_mb": 78.1, "tput": 46956.0},
        "Go":      {"time_ms": 420,  "energy_j": 10.4, "cpu": 96.5, "mem_mb": 42.0, "tput": 128571.0},
        "Rust":    {"time_ms": 210,  "energy_j": 4.9,  "cpu": 99.1, "mem_mb": 24.5, "tput": 257142.0},
    },
    "Sorting": {
        "Python": {"time_ms": 1450, "energy_j": 36.2, "cpu": 94.0, "mem_mb": 88.5, "tput": 689655.0},
        "Node.js": {"time_ms": 680,  "energy_j": 16.5, "cpu": 92.4, "mem_mb": 94.0, "tput": 1470588.0},
        "Go":      {"time_ms": 310,  "energy_j": 7.6,  "cpu": 95.0, "mem_mb": 48.0, "tput": 3225806.0},
        "Rust":    {"time_ms": 160,  "energy_j": 3.8,  "cpu": 97.2, "mem_mb": 28.2, "tput": 6250000.0},
    },
    "JSON Parsing": {
        "Python": {"time_ms": 2100, "energy_j": 52.4, "cpu": 89.0, "mem_mb": 110.0, "tput": 35714.0},
        "Node.js": {"time_ms": 520,  "energy_j": 12.8, "cpu": 88.5, "mem_mb": 85.0,  "tput": 144230.0},
        "Go":      {"time_ms": 480,  "energy_j": 11.6, "cpu": 91.0, "mem_mb": 52.0,  "tput": 156250.0},
        "Rust":    {"time_ms": 290,  "energy_j": 6.8,  "cpu": 94.0, "mem_mb": 31.0,  "tput": 258620.0},
    },
    "Cryptographic Hashing": {
        "Python": {"time_ms": 1850, "energy_j": 44.8, "cpu": 96.0, "mem_mb": 45.0, "tput": 22162.0},
        "Node.js": {"time_ms": 710,  "energy_j": 17.2, "cpu": 94.0, "mem_mb": 58.0, "tput": 57746.0},
        "Go":      {"time_ms": 340,  "energy_j": 8.3,  "cpu": 96.0, "mem_mb": 38.0, "tput": 120588.0},
        "Rust":    {"time_ms": 190,  "energy_j": 4.5,  "cpu": 98.0, "mem_mb": 22.0, "tput": 215789.0},
    },
    "File Processing": {
        "Python": {"time_ms": 1600, "energy_j": 38.5, "cpu": 72.0, "mem_mb": 65.0, "tput": 18.75},
        "Node.js": {"time_ms": 1250, "energy_j": 29.8, "cpu": 74.0, "mem_mb": 72.0, "tput": 24.0},
        "Go":      {"time_ms": 820,  "energy_j": 19.5, "cpu": 78.0, "mem_mb": 45.0, "tput": 36.58},
        "Rust":    {"time_ms": 610,  "energy_j": 14.2, "cpu": 80.0, "mem_mb": 32.0, "tput": 49.18},
    }
}

def seed_demo_dataset(db: Session, force: bool = False):
    existing_count = db.query(BenchmarkRun).filter_by(data_source="DEMO DATA").count()
    if existing_count > 0 and not force:
        return

    now = datetime(2000, 1, 3, tzinfo=timezone.utc)
    base_time = now - timedelta(days=2)

    configs = [
        # Standard native baseline across all workloads and languages
        {"deployment": "Native", "optimization": "Default", "concurrency": 1},
        # Optimized configuration
        {"deployment": "Native", "optimization": "Optimized", "concurrency": 1},
        # Concurrency 2
        {"deployment": "Native", "optimization": "Default", "concurrency": 2},
        # Concurrency 4
        {"deployment": "Native", "optimization": "Default", "concurrency": 4},
        # Docker comparison
        {"deployment": "Docker", "optimization": "Default", "concurrency": 1},
    ]

    time_offset_min = 0

    for workload, lang_profiles in WORKLOAD_PROFILES.items():
        for lang, base_metrics in lang_profiles.items():
            for cfg in configs:
                # Apply realistic scaling factors
                # Optimization reduces time by ~20% and energy by ~18%
                opt_factor = 0.80 if cfg["optimization"] == "Optimized" else 1.0
                opt_energy_factor = 0.82 if cfg["optimization"] == "Optimized" else 1.0

                # Docker adds ~8% time and ~10% energy overhead
                docker_factor = 1.08 if cfg["deployment"] == "Docker" else 1.0
                docker_energy = 1.10 if cfg["deployment"] == "Docker" else 1.0

                # Concurrency speeds up multi-threaded tasks with slight CPU/energy overhead
                c = cfg["concurrency"]
                conc_speedup = 1.0 / (1.0 + (c - 1) * 0.65)
                conc_energy = 1.0 + (c - 1) * 0.12

                t_base = base_metrics["time_ms"] * opt_factor * docker_factor * conc_speedup
                e_base = base_metrics["energy_j"] * opt_energy_factor * docker_energy * conc_energy
                cpu_base = min(99.5, base_metrics["cpu"] * (1.0 + (c - 1) * 0.05))
                mem_base = base_metrics["mem_mb"] * (1.15 if cfg["deployment"] == "Docker" else 1.0)
                tput_base = base_metrics["tput"] / (opt_factor * docker_factor * conc_speedup)

                created_at = base_time + timedelta(minutes=time_offset_min)
                time_offset_min += 15

                exp = Experiment(
                    workload=workload,
                    language=lang,
                    deployment=cfg["deployment"],
                    optimization=cfg["optimization"],
                    concurrency=c,
                    repetitions=3,
                    status="SUCCESS",
                    created_at=created_at,
                    system_info_snapshot=json.dumps({
                        "platform": "Demo Baseline Reference Host",
                        "arch": "x86_64",
                        "energy_meter": "Intel RAPL (Demo Seeded Dataset)"
                    })
                )
                db.add(exp)
                db.flush()

                # Generate 3 repetitions with slight physical variance (+- 2-4%)
                variance_ratios = [0.99, 1.01, 1.00]
                for r_idx, v in enumerate(variance_ratios):
                    run = BenchmarkRun(
                        experiment_id=exp.id,
                        run_number=r_idx + 1,
                        execution_time_ms=round(t_base * v, 2),
                        energy_joules=round(e_base * v, 3),
                        energy_available=True,
                        data_source="DEMO DATA",
                        cpu_percent=round(cpu_base * (1.0 + (v - 1.0) * 0.5), 1),
                        memory_mb=round(mem_base * v, 1),
                        throughput=round(tput_base / v, 2),
                        status="SUCCESS",
                        error_message=None,
                        created_at=created_at + timedelta(seconds=(r_idx + 1) * 2)
                    )
                    db.add(run)

    db.commit()
