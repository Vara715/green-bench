"""Persistent single-host research scheduler shared by the API and CLI."""

import os
import random
import statistics
import subprocess
import tempfile
import threading
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from sqlalchemy import func, update

from app.core.config import DATA_DIR
from app.research.lease import Busy, lock_host
from app.core.energy_monitor import EnergyMonitor
from app.core.runner import prepare, execute, ToolchainUnavailable, BenchmarkFailure
from app.core.system_info import get_system_info, temperature
from app.database.connection import SessionLocal
from app.database.models import BenchmarkRun, Calibration, Campaign, Experiment, Trial
from app.research.design import Manifest, cells, fingerprint, git_commit
from app.research.workloads import fixture
from app.research.source import software_digest


def now():
    return datetime.now(timezone.utc)


def host_profile():
    info = get_system_info()
    identity = DATA_DIR / "host-id"
    try:
        with identity.open("x") as f:
            f.write(uuid4().hex)
    except FileExistsError:
        pass
    info["host_id"] = fingerprint(
        [
            identity.read_text(),
            info["cpu_model"],
            info["kernel"],
            info["governor"],
            info["intel_no_turbo"],
            info["boost"],
            info["total_ram_gb"],
        ]
    )[:24]
    return info


def calibrate(db, windows, seconds, host):
    samples = []
    meter = EnergyMonitor()
    if meter.is_supported:
        for _ in range(windows):
            meter.start()
            start = time.perf_counter()
            while (remaining := seconds - (time.perf_counter() - start)) > 0:
                time.sleep(min(0.1, remaining))
                meter.sample()
            duration = time.perf_counter() - start
            reading = meter.stop()
            raw = reading["energy_joules"]
            samples.append(
                dict(
                    seconds=duration,
                    raw_joules=raw,
                    watts=raw / duration if raw is not None else None,
                    domains=reading["domains"],
                )
            )
    watts = [s["watts"] for s in samples if s["watts"] is not None]
    valid = len(watts) == windows
    details = dict(
        id=uuid4().hex,
        timestamp=now().isoformat(),
        host=host,
        windows=windows,
        window_seconds=seconds,
        samples=samples,
        mean_watts=statistics.mean(watts) if valid else None,
        sd_watts=statistics.stdev(watts) if valid else None,
        status="SUCCESS" if valid else "UNAVAILABLE",
    )
    db.add(Calibration(id=details["id"], details=details))
    db.commit()
    return details


def create(db, manifest):
    cid = str(manifest.campaign_id)
    if db.get(Campaign, cid):
        raise ValueError(
            "Campaign identifier already exists. Import with a new campaign_id to reproduce it."
        )
    db.add(Campaign(id=cid, manifest=manifest.model_dump(mode="json"), state="READY"))
    db.flush()
    schedule = []
    for c in cells(manifest):
        exp = Experiment(
            campaign_id=cid,
            treatment=c,
            workload=c["workload"],
            language=c["language"],
            optimization=c["optimization"],
            deployment=c["deployment"],
            concurrency=c["concurrency"],
            repetitions=manifest.repetitions,
            status="PENDING" if c["applicable"] else "INAPPLICABLE",
        )
        db.add(exp)
        db.flush()
        for r in range(1, manifest.repetitions + 1):
            schedule.append(
                Trial(
                    campaign_id=cid,
                    experiment_id=exp.id,
                    repetition=r,
                    state=exp.status,
                    reason=None if c["applicable"] else c["rationale"],
                )
            )
    random.Random(manifest.seed).shuffle(schedule)
    for i, t in enumerate(schedule, 1):
        t.position = i
    db.add_all(schedule)
    db.commit()
    return cid


def get(db, cid):
    campaign = db.get(Campaign, str(cid))
    if campaign is None:
        raise KeyError("Unknown campaign")
    return campaign


def summary(db, cid):
    c = get(db, cid)
    counts = dict(
        db.query(Trial.state, func.count())
        .filter_by(campaign_id=c.id)
        .group_by(Trial.state)
        .all()
    )
    current = db.query(Trial).filter_by(campaign_id=c.id, state="RUNNING").first()
    remaining_seconds = None
    if c.state == "RUNNING" and counts.get("PENDING"):
        queued = dict(
            db.query(Trial.experiment_id, func.count())
            .filter_by(campaign_id=c.id, state="PENDING")
            .group_by(Trial.experiment_id)
        )
        samples = {}
        for eid, ms in (
            db.query(Trial.experiment_id, BenchmarkRun.execution_time_ms)
            .join(BenchmarkRun, Trial.run_id == BenchmarkRun.id)
            .filter(
                Trial.campaign_id == c.id,
                Trial.state.in_(["PARTIAL", "SUCCESS"]),
                BenchmarkRun.execution_time_ms.isnot(None),
            )
        ):
            samples.setdefault(eid, []).append(ms / 1000)
        if queued.keys() <= samples.keys():
            remaining_seconds = sum(
                n * (statistics.median(samples[eid]) + c.manifest["cooldown_seconds"])
                for eid, n in queued.items()
            )
    ended = c.finished or now().replace(tzinfo=None)
    elapsed = (
        (ended.replace(tzinfo=None) - c.started.replace(tzinfo=None)).total_seconds()
        if c.started
        else None
    )
    return dict(
        elapsed_seconds=elapsed,
        estimated_remaining_workload_seconds=remaining_seconds,
        id=c.id,
        name=c.manifest["name"],
        state=c.state,
        stage=c.stage,
        counts=counts,
        total=sum(counts.values()),
        started=c.started,
        finished=c.finished,
        created_at=c.manifest["created_at"],
        error=c.error,
        current_configuration=db.get(Experiment, current.experiment_id).treatment
        if current
        else None,
        host_id=(c.host or {}).get("host_id"),
        calibration_id=c.calibration_id,
    )


def reconcile(db):
    for c in db.query(Campaign).filter(
        Campaign.state.in_(["RUNNING", "PAUSING", "CANCELLING"])
    ):
        cancelled = c.state == "CANCELLING"
        c.state = "CANCELLED" if cancelled else "INTERRUPTED"
        c.stage = "Cancelled" if cancelled else "Recovery required"
        for t in db.query(Trial).filter_by(campaign_id=c.id, state="RUNNING"):
            t.state = "INTERRUPTED"
            t.reason = "Controller interrupted before the observation was committed"
            r = BenchmarkRun(
                experiment_id=t.experiment_id,
                run_number=t.repetition,
                status=t.state,
                error_message=t.reason,
                data_source="REAL",
                energy_available=False,
                research={
                    "checksum_valid": False,
                    "host_id": (c.host or {}).get("host_id"),
                    "calibration_id": c.calibration_id,
                    "quality": ["Interrupted observation"],
                },
            )
            db.add(r)
            db.flush()
            t.run_id = r.id
        if cancelled:
            db.query(Trial).filter_by(campaign_id=c.id, state="PENDING").update(
                {"state": "CANCELLED"}
            )
            c.finished = now()
    db.commit()


def recover():
    try:
        lock = lock_host()
    except Busy:
        return
    with lock, SessionLocal() as db:
        reconcile(db)


def action(db, cid, operation, confirm=False, background=True):
    c = get(db, cid)
    if operation in ("pause", "cancel"):
        if operation == "cancel" and c.state in ("READY", "PAUSED", "INTERRUPTED"):
            c.state = "CANCELLED"
            c.finished = now()
            db.query(Trial).filter(
                Trial.campaign_id == cid, Trial.state.in_(["PENDING", "INTERRUPTED"])
            ).update({"state": "CANCELLED"})
        else:
            count = db.execute(
                update(Campaign)
                .where(Campaign.id == cid, Campaign.state.in_(["RUNNING", "PAUSING"]))
                .values(state="PAUSING" if operation == "pause" else "CANCELLING")
            ).rowcount
            if not count:
                raise ValueError("Campaign is not running")
        db.commit()
        return summary(db, cid)
    allowed = {
        "start": ["READY"],
        "resume": ["PAUSED", "INTERRUPTED"],
        "retry": ["PARTIAL", "FAILED", "UNAVAILABLE"],
    }
    if operation not in allowed:
        raise ValueError("Unknown campaign action")
    lock = lock_host()
    try:
        reconcile(db)
        db.refresh(c)
        if c.state not in allowed[operation]:
            raise ValueError(f"Cannot {operation} campaign in state {c.state}")
        total = db.query(Trial).filter_by(campaign_id=cid).count()
        if (total > 100 or c.manifest["mode"] == "full") and not confirm:
            raise ValueError("Explicit confirmation required for long campaign")
        if (
            operation == "retry"
            and not db.query(Trial.id)
            .filter(
                Trial.campaign_id == cid,
                Trial.state.in_(["FAILED", "UNAVAILABLE", "INTERRUPTED"]),
            )
            .first()
        ):
            raise ValueError(
                "No failed, interrupted or unavailable trial is eligible for retry"
            )
        if operation != "start":
            states = (
                ["INTERRUPTED"]
                if operation == "resume"
                else ["FAILED", "UNAVAILABLE", "INTERRUPTED"]
            )
            db.query(Trial).filter(
                Trial.campaign_id == cid, Trial.state.in_(states)
            ).update({"state": "PENDING", "reason": None})
        c.state = "RUNNING"
        c.stage = "Preflight"
        c.finished = None
        c.error = None
        if not c.started:
            c.started = now()
        db.commit()
        if background:
            threading.Thread(target=worker, args=(cid, lock), daemon=True).start()
        else:
            worker(cid, lock)
    except BaseException:
        lock.close()
        raise
    db.expire_all()
    return summary(db, cid)


def worker(cid, lock):
    with lock, SessionLocal() as db:
        c = get(db, cid)
        try:
            run_schedule(db, c)
        except Exception as exc:
            db.rollback()
            c = get(db, cid)
            c.state = "INTERRUPTED"
            c.error = str(exc)[:1000]
            c.stage = "Stopped"
            db.query(Trial).filter_by(campaign_id=cid, state="RUNNING").update(
                {"state": "INTERRUPTED", "reason": c.error}
            )
            db.commit()


def run_schedule(db, c):
    m = Manifest.model_validate(c.manifest)
    host = host_profile()
    if c.host and c.host["host_id"] != host["host_id"]:
        raise ValueError("Host conditions changed since the checkpoint")
    if m.min_disk_mb > host["disk_free_mb"]:
        raise ValueError("Insufficient free disk space")
    if not set(m.affinity) <= os.sched_getaffinity(0):
        raise ValueError("Requested affinity unavailable")
    if m.require_energy and not host["rapl_available"]:
        raise ValueError("Manifest requires readable package energy counters")
    actual_commit = git_commit()
    host["software_sha256"] = software_digest()
    if c.host and c.host.get("software_sha256") not in (None, host["software_sha256"]):
        raise ValueError("Application or workload sources changed since the checkpoint")
    c.host = host
    c.stage = "Preparing"
    db.commit()
    pending = (
        db.query(Trial)
        .filter_by(campaign_id=c.id, state="PENDING")
        .order_by(Trial.position)
        .all()
    )
    builds = {}
    warmed = set()

    def state():
        return db.query(Campaign.state).filter_by(id=c.id).scalar()

    def stage(label):
        c.stage = label
        db.commit()

    with tempfile.TemporaryDirectory() as tmp:
        inputs = {}
        for exp in db.query(Experiment).filter(
            Experiment.id.in_({t.experiment_id for t in pending})
        ):
            if state() != "RUNNING":
                break
            cfg = exp.treatment
            key = (cfg["workload"], cfg["size"])
            if key not in inputs:
                folder = Path(tmp) / str(len(inputs))
                folder.mkdir()
                inputs[key] = (folder, fixture(*key, m.seed, folder))
            key = (
                cfg["language"],
                cfg["workload"],
                cfg["deployment"],
                cfg["optimization"],
            )
            if key not in builds:
                try:
                    builds[key] = prepare(cfg)
                except (
                    RuntimeError,
                    OSError,
                    TimeoutError,
                    subprocess.TimeoutExpired,
                ) as e:
                    builds[key] = e
        stage("Idle calibration")
        calibration = calibrate(db, m.idle_windows, m.idle_seconds, host)
        c.calibration_id = calibration["id"]
        db.commit()
        if m.require_energy and calibration["mean_watts"] is None:
            raise ValueError("Idle calibration failed")
        for t in pending:
            if state() != "RUNNING":
                break
            exp = db.get(Experiment, t.experiment_id)
            cfg = exp.treatment
            build = builds[
                cfg["language"], cfg["workload"], cfg["deployment"], cfg["optimization"]
            ]
            folder, oracle = inputs[cfg["workload"], cfg["size"]]
            t.state = "RUNNING"
            exp.status = "RUNNING"
            stage("Warm-up" if exp.id not in warmed else "Cooldown")
            outcome = dict(
                data_source="REAL",
                checksum_valid=False,
                input_identifier=oracle["input_identifier"],
                expected_checksum=oracle["output_checksum"],
                git_commit=actual_commit,
                software_sha256=host["software_sha256"],
                host_id=host["host_id"],
                calibration_id=calibration["id"],
                quality=[],
                manifest_version=m.schema_version,
            )
            try:
                if isinstance(build, Exception):
                    raise build
                outcome.update({k: v for k, v in build.items() if k != "command"})
                for _ in range(m.warmups if exp.id not in warmed else 0):
                    execute(
                        build,
                        cfg,
                        oracle,
                        folder,
                        m.timeout_seconds,
                        affinity=m.affinity,
                        cancel=lambda: state() == "CANCELLING",
                    )
                warmed.add(exp.id)
                stage("Cooldown")
                deadline = time.monotonic() + m.cooldown_seconds
                while (remaining := deadline - time.monotonic()) > 0:
                    if state() == "CANCELLING":
                        raise InterruptedError("Cancelled during cooldown")
                    time.sleep(min(0.25, remaining))
                temp = temperature()
                outcome["temperature_c"] = temp
                if temp is not None and temp > m.max_temperature_c:
                    raise RuntimeError("Temperature exceeds manifest limit")
                stage("Measuring")
                outcome.update(
                    execute(
                        build,
                        cfg,
                        oracle,
                        folder,
                        m.timeout_seconds,
                        calibration["mean_watts"],
                        m.affinity,
                        lambda: state() == "CANCELLING",
                    )
                )
                if host["background_cpu_percent"] > m.background_warning_percent:
                    outcome["quality"].append("Elevated preflight CPU load")
                status = (
                    "SUCCESS"
                    if outcome["adjusted_energy_joules"] is not None
                    and outcome["adjusted_energy_joules"] > 0
                    else "PARTIAL"
                )
                reason = None
            except Exception as exc:
                if isinstance(exc, BenchmarkFailure):
                    if c.stage == "Measuring":
                        outcome.update(exc.metrics)
                    else:
                        outcome["warmup_error"] = str(exc)
                status = (
                    "UNAVAILABLE"
                    if isinstance(exc, ToolchainUnavailable)
                    else "CANCELLED"
                    if isinstance(exc, InterruptedError)
                    or getattr(exc, "cancelled", False)
                    else "FAILED"
                )
                reason = str(exc)[:1000]
            run = BenchmarkRun(
                experiment_id=exp.id,
                run_number=t.repetition,
                status=status,
                error_message=reason,
                research=outcome,
                energy_joules=outcome.get("raw_energy_joules"),
                energy_available=outcome.get("raw_energy_joules") is not None,
                data_source="REAL",
                **{
                    k: outcome.get(k)
                    for k in (
                        "cpu_percent",
                        "execution_time_ms",
                        "memory_mb",
                        "throughput",
                    )
                },
            )
            db.add(run)
            db.flush()
            t.run_id = run.id
            t.state = status
            t.reason = reason
            db.flush()
            counts = Counter(
                s for (s,) in db.query(Trial.state).filter_by(experiment_id=exp.id)
            )
            exp.completed_runs = exp.repetitions - counts["PENDING"]
            exp.stage = "Checkpoint"
            exp.status = (
                "PENDING"
                if counts["PENDING"]
                else next(iter(counts))
                if len(counts) == 1
                else "PARTIAL"
            )
            db.commit()
    current = state()
    if current == "PAUSING":
        c.state = "PAUSED"
    elif current == "CANCELLING":
        db.query(Trial).filter_by(campaign_id=c.id, state="PENDING").update(
            {"state": "CANCELLED"}
        )
        c.state = "CANCELLED"
    else:
        counts = summary(db, c.id)["counts"]
        applicable = {k for k, n in counts.items() if n and k != "INAPPLICABLE"}
        c.state = (
            next(iter(applicable))
            if len(applicable) == 1
            else ("PARTIAL" if applicable else "INAPPLICABLE")
        )
    c.stage = "Checkpoint" if c.state == "PAUSED" else "Finished"
    c.finished = now()
    db.commit()
    if c.state != "PAUSED":
        from app.research.dataset import Selection, coverage, records
        from app.research.reporting import dump

        folder = DATA_DIR / "campaigns" / c.id
        folder.mkdir(parents=True, exist_ok=True)
        dump(
            folder / "completion.json",
            dict(
                campaign=summary(db, c.id),
                coverage=coverage(records(db, Selection(campaign_id=c.id))),
            ),
        )
