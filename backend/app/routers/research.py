import io
import json
import statistics
from collections import defaultdict
from typing import Annotated, Literal
from uuid import UUID
from fastapi import APIRouter, Depends, Query, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import Field
from sqlalchemy.orm import Session
from app.core.config import DATA_DIR
from app.core.system_info import get_system_info
from app.database.connection import get_db
from app.database.models import (
    Campaign,
    ResearchArtifact,
    Calibration,
    Experiment,
    BenchmarkRun,
)
from app.ml.predictor import Training, Prediction, train, predict, details
from app.research import controller
from app.research.dashboard import pilot_estimate, dashboard_plots
from app.research import contracts
from app.research.source import software_digest
from app.research.imports import ImportRequest, ingest, imported
from app.research.catalog import catalog, validate_ports
from app.research.dataset import Selection, coverage, records, verified
from app.research.design import Manifest, Strict, preview, PROFILES_BY_LANGUAGE
from app.research.recommend import Constraints, recommendations
from app.research.reporting import Report, generate, csv_frame, public_rows
from app.research.statistics import analysis, hypotheses
from app.routers.dashboard import get_dashboard_data

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


@router.get("/system/capabilities")
def capabilities():
    return dict(host=get_system_info(), profiles=PROFILES_BY_LANGUAGE)


@router.get("/system/preflight")
def preflight():
    return get_system_info()


@router.get("/measurement/status")
def measurement():
    from app.core.energy_monitor import EnergyMonitor

    meter = EnergyMonitor()
    return dict(
        available=meter.is_supported,
        domains={k: name for k, (name, _, _) in meter.domains.items()},
        unit="J",
        scope="CPU package",
    )


@router.get("/benchmarks")
def benchmarks():
    return catalog()


@router.post("/benchmarks/validate")
def validate(m: Manifest):
    return validate_ports(m)


class CalibrationPolicy(Strict):
    windows: int = Field(3, ge=2, le=30)
    seconds: float = Field(1.0, ge=0.05, le=60)


@router.post("/calibrations")
def calibrate(policy: CalibrationPolicy, db: DB):
    with controller.lock_host():
        return controller.calibrate(
            db, policy.windows, policy.seconds, controller.host_profile()
        )


@router.get("/calibrations")
def calibrations(db: DB):
    return [c.details for c in db.query(Calibration)]


@router.post("/campaigns/preview", response_model=contracts.Preview)
def plan(m: Manifest, db: DB):
    result = preview(m)
    host = controller.host_profile()
    return dict(
        **result,
        manifest=m.model_dump(mode="json"),
        host=host,
        estimated_execution_seconds=pilot_estimate(
            db,
            result["configurations"],
            m.repetitions,
            m.warmups,
            m.cooldown_seconds,
            host["host_id"],
            software_digest(),
        ),
    )


@router.post("/campaigns", status_code=201, response_model=contracts.Progress)
def create(m: Manifest, db: DB):
    return controller.summary(db, controller.create(db, m))


@router.get("/campaigns", response_model=list[contracts.Progress])
def campaigns(db: DB):
    return [
        controller.summary(db, c.id)
        for c in db.query(Campaign).order_by(Campaign.manifest["created_at"].desc())
    ]


@router.get("/campaigns/{cid}", response_model=contracts.Progress)
@router.get("/campaigns/{cid}/progress", response_model=contracts.Progress)
def campaign(cid: str, db: DB):
    return controller.summary(db, cid)


@router.get("/campaigns/{cid}/manifest")
def manifest(cid: str, db: DB):
    return controller.get(db, cid).manifest


@router.post("/campaigns/{cid}/{operation}", response_model=contracts.Progress)
def control(
    cid: str,
    operation: Literal["start", "pause", "resume", "cancel", "retry"],
    db: DB,
    confirm: bool = False,
):
    return controller.action(db, cid, operation, confirm)


@router.get("/analysis/coverage")
def completeness(s: Annotated[Selection, Query()], db: DB):
    return coverage(records(db, s))


@router.post("/analysis/factorial", response_model=contracts.AnalysisResult)
def factorial(s: Selection, db: DB):
    return analysis(records(db, s), s.target)


@router.get("/statistics")
def stats(s: Annotated[Selection, Query()], db: DB):
    return factorial(s, db)


@router.post("/analysis/hypotheses")
def tests(s: Selection, db: DB):
    return hypotheses(records(db, s), s.target)


@router.post("/predictions/train", response_model=contracts.ModelTrainingResult)
def training(req: Training, db: DB):
    return train(db, req)


@router.post("/predictions/predict", response_model=contracts.Estimate)
def prediction(req: Prediction, db: DB):
    return predict(db, req)


@router.get("/models")
def models(db: DB, campaign_id: str | None = None):
    q = db.query(ResearchArtifact).filter_by(kind="model")
    if campaign_id:
        q = q.filter_by(campaign_id=campaign_id)
    return [
        {
            k: m[k]
            for k in (
                "id",
                "mode",
                "winner",
                "samples",
                "groups",
                "target",
                "host_id",
                "timestamp",
                "evaluation",
                "feature_schema",
                "stale",
            )
        }
        for a in q
        for m in [details(db, a.id)]
    ]


@router.get("/models/{mid}")
def model(mid: str, db: DB):
    return details(db, mid)


@router.get("/models/{mid}/evaluation")
def evaluation(mid: str, db: DB):
    return details(db, mid)["evaluation"]


@router.get("/models/{mid}/importance")
def importance(mid: str, db: DB):
    return details(db, mid)["importance"]


@router.post("/recommendations")
def recommend(req: Constraints, db: DB):
    return recommendations(db, req)


@router.post("/reports/generate", response_model=contracts.ReportResult)
def report(req: Report, db: DB):
    return generate(db, req)


@router.get("/reports")
def reports(db: DB, campaign_id: str | None = None):
    q = db.query(ResearchArtifact).filter_by(kind="report")
    if campaign_id:
        q = q.filter_by(campaign_id=campaign_id)
    return [a.details for a in q]


@router.get("/reports/{rid}")
def download(
    rid: UUID, db: DB, format: Literal["json", "zip", "html", "md", "pdf"] = "json"
):
    a = db.get(ResearchArtifact, rid.hex)
    if not a or a.kind != "report":
        raise KeyError("Unknown report")
    if format == "json":
        return a.details
    root = DATA_DIR / "reports" / rid.hex
    return FileResponse(
        root.with_suffix(".zip") if format == "zip" else root / ("report." + format),
        filename=f"greenbench-{rid.hex[:8]}.{format}",
    )


class Filters(Strict):
    campaign_id: str | None = None
    data_source: Literal["LIVE", "REAL", "DEMO DATA", "LEGACY", "IMPORTED"] = "LIVE"
    language: str | None = None
    workload: str | None = None
    size: str | None = None
    host_id: str | None = None
    optimization: str | None = None
    deployment: str | None = None
    concurrency: int | None = None
    status: str | None = None
    valid: bool | None = None
    search: str = ""
    sort_by: Literal[
        "scheduled_order",
        "created_at",
        "language",
        "workload",
        "execution_time_ms",
        "raw_energy_joules",
        "adjusted_energy_joules",
        "status",
        "memory_mb",
    ] = "scheduled_order"
    sort_order: Literal["asc", "desc"] = "asc"
    limit: int = Field(50, ge=1, le=500)
    offset: int = Field(0, ge=0)


def select(db, f):
    if f.data_source in ("LIVE", "REAL"):
        ids = [f.campaign_id] if f.campaign_id else [c.id for c in db.query(Campaign)]
        rows = [
            r
            for cid in ids
            for r in records(
                db,
                Selection(
                    campaign_id=cid, workload=f.workload, size=f.size, host_id=f.host_id
                ),
            )
        ]
    else:
        q = (
            db.query(BenchmarkRun, Experiment)
            .join(Experiment)
            .filter(Experiment.campaign_id.is_(None))
        )
        if f.data_source == "LEGACY":
            q = q.filter(~BenchmarkRun.data_source.in_(["DEMO DATA", "IMPORTED"]))
        else:
            q = q.filter(BenchmarkRun.data_source == f.data_source)
        rows = [
            dict(
                workload=e.workload,
                language=e.language,
                optimization=e.optimization,
                concurrency=e.concurrency,
                deployment=e.deployment,
                status=r.status,
                run_id=r.id,
                configuration_id=e.id,
                repetition=r.run_number,
                timestamp=r.created_at.isoformat(),
                execution_time_ms=r.execution_time_ms,
                raw_energy_joules=r.energy_joules,
                memory_mb=r.memory_mb,
                cpu_percent=r.cpu_percent,
                throughput=r.throughput,
                source=r.data_source,
                checksum_valid=None,
            )
            for r, e in q
        ]
    if f.data_source == "IMPORTED":
        rows.extend(imported(db))
    for k in (
        "campaign_id",
        "language",
        "workload",
        "size",
        "host_id",
        "optimization",
        "deployment",
        "concurrency",
        "status",
    ):
        if getattr(f, k) is not None:
            rows = [r for r in rows if r.get(k) == getattr(f, k)]
    if f.valid is not None:
        rows = [
            r
            for r in rows
            if bool(verified(r) and (r.get("adjusted_energy_joules") or 0) > 0)
            == f.valid
        ]
    if f.search:
        rows = [
            r
            for r in rows
            if f.search.lower()
            in " ".join(
                str(r.get(k, ""))
                for k in (
                    "language",
                    "workload",
                    "status",
                    "error",
                    "source",
                    "fingerprint",
                )
            ).lower()
        ]
    key = "timestamp" if f.sort_by == "created_at" else f.sort_by
    rows.sort(
        key=lambda r: (r.get(key) is None, r.get(key)), reverse=f.sort_order == "desc"
    )
    for r in rows:
        r.update(
            id=r.get("run_id"),
            experiment_id=r.get("configuration_id"),
            created_at=r.get("timestamp"),
            run_number=r.get("repetition"),
            energy_joules=r.get("raw_energy_joules"),
            energy_available=r.get("raw_energy_joules") is not None,
            data_source=r.get("source"),
            error_message=r.get("error"),
        )
    return rows


@router.get("/results", response_model=contracts.RecordPage)
@router.get("/dataset", response_model=contracts.RecordPage)
def dataset(f: Annotated[Filters, Query()], db: DB):
    rows = select(db, f)
    return dict(
        total=len(rows),
        limit=f.limit,
        offset=f.offset,
        items=rows[f.offset : f.offset + f.limit],
    )


@router.get("/dataset/export/{format}")
def export(
    format: Literal["csv", "json", "parquet"], f: Annotated[Filters, Query()], db: DB
):
    rows = public_rows(select(db, f))
    if format == "json":
        body = json.dumps(rows)
        mime = "application/json"
    elif format == "csv":
        body = csv_frame(rows).to_csv(index=False)
        mime = "text/csv"
    else:
        stream = io.BytesIO()
        try:
            csv_frame(rows).to_parquet(stream, index=False)
        except ImportError:
            raise HTTPException(
                409, "Install optional pyarrow in the project environment for Parquet"
            )
        body = stream.getvalue()
        mime = "application/octet-stream"
    return Response(
        body,
        media_type=mime,
        headers={"Content-Disposition": f'attachment; filename="greenbench.{format}"'},
    )


@router.get("/results/compare")
def compare(
    db: DB,
    campaign_id: str,
    workload: str,
    size: str = "small",
    deployment: str = "Native",
    optimization: str = "O2",
    concurrency: int = 1,
):
    rows = select(
        db,
        Filters(
            campaign_id=campaign_id,
            workload=workload,
            size=size,
            deployment=deployment,
            optimization=optimization,
            concurrency=concurrency,
        ),
    )
    groups = defaultdict(list)
    for r in rows:
        if verified(r):
            groups[r["language"]].append(r)
    result = []
    for lang, g in groups.items():
        record = dict(language=lang, sample_size=len(g))
        for k in (
            "raw_energy_joules",
            "adjusted_energy_joules",
            "execution_time_ms",
            "cpu_percent",
            "memory_mb",
            "throughput",
            "energy_efficiency",
        ):
            vals = [
                r[k]
                for r in g
                if r.get(k) is not None and (k != "adjusted_energy_joules" or r[k] > 0)
            ]
            record[k] = (
                dict(
                    n=len(vals),
                    median=statistics.median(vals),
                    min=min(vals),
                    max=max(vals),
                )
                if vals
                else None
            )
        result.append(record)
    return dict(comparison=result, workload=workload, size=size)


@router.get("/dashboard")
def dashboard(
    db: DB,
    data_source: Literal["LIVE", "DEMO DATA"] = "LIVE",
    campaign_id: str | None = None,
    workload: str = "Sorting",
    size: str = "small",
    optimization: str = "O2",
    concurrency: int = 1,
):
    if data_source == "DEMO DATA":
        return get_dashboard_data("DEMO DATA", db)
    ids = [c.id for c in db.query(Campaign)]
    rows = [r for cid in ids for r in records(db, Selection(campaign_id=cid))]
    recent = campaigns(db)[:10]
    selected = campaign_id or (recent[0]["id"] if recent else None)
    plots = dashboard_plots(
        [r for r in rows if r["campaign_id"] == selected],
        workload,
        size,
        optimization,
        concurrency,
    )
    return dict(
        **coverage(rows),
        plots=plots,
        campaigns=len(ids),
        languages=sorted({r["language"] for r in rows if verified(r)}),
        workloads=sorted({r["workload"] for r in rows if verified(r)}),
        models=db.query(ResearchArtifact).filter_by(kind="model").count(),
        recent=recent,
        measurement=measurement(),
    )


@router.post("/dataset/import")
def import_dataset(request: ImportRequest, db: DB):
    return ingest(db, request)
