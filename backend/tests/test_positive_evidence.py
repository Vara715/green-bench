"""Synthetic test fixture confined to pytest's temporary database. Never export as research."""

from app.research import controller
from app.research.design import Manifest
from app.database.models import Trial, Experiment, BenchmarkRun
from app.research.dataset import Selection, records
from app.research.reporting import Report, generate
from app.research.recommend import Constraints, recommendations
from app.ml.predictor import Training, train, predict, Prediction
from app.core.config import DATA_DIR
import numpy as np


def test_positive_evidence_pipeline(db):
    m = Manifest(
        languages=["Go", "Rust", "Python"],
        workloads=["Sorting"],
        concurrencies=[1, 2],
        deployments=["Docker", "Native"],
        repetitions=5,
    )
    cid = controller.create(db, m)
    rng = np.random.default_rng(28)
    for t in db.query(Trial).filter_by(campaign_id=cid):
        e = db.get(Experiment, t.experiment_id)
        energy = float(
            5 + 2 * e.concurrency + (e.language == "Python") + 0.2 * rng.normal()
        )
        meta = dict(
            checksum_valid=True,
            host_id="isolated-test-fixture",
            raw_energy_joules=energy + 1,
            adjusted_energy_joules=energy,
            execution_time_ms=float(2 + e.concurrency),
            cpu_percent=95,
            memory_mb=12,
            throughput=200,
            completed_work_units=256,
        )
        run = BenchmarkRun(
            experiment_id=e.id,
            run_number=t.repetition,
            status="SUCCESS",
            energy_joules=energy + 1,
            energy_available=True,
            data_source="REAL",
            research=meta,
            execution_time_ms=meta["execution_time_ms"],
        )
        db.add(run)
        db.flush()
        t.run_id = run.id
        t.state = "SUCCESS"
    db.commit()
    models = train(db, Training(campaign_id=cid, candidate="linear", folds=2))["models"]
    for model in models:
        row = records(db, Selection(campaign_id=cid))[0]
        args = {k: row[k] for k in model["feature_schema"]}
        assert (
            predict(db, Prediction(**args, model_id=model["id"]))["evaluation"]["mae"]
            >= 0
        )
    rec = recommendations(
        db,
        Constraints(
            campaign_id=cid, size="small", workload="Sorting", model_id=models[0]["id"]
        ),
    )
    assert rec["lowest_energy"]["n"] > 0 and len(rec["pareto"]) > 0
    report = generate(
        db,
        Report(
            campaign_id=cid,
            carbon_intensity=100,
            intensity_source="test-only assumption",
        ),
    )
    path = DATA_DIR / "reports" / report["id"]
    assert (path / "report.pdf").read_bytes().startswith(b"%PDF")
    assert len(report["figures"]) > 10
    assert (path / "tables/Table-III-reference-cell-measured-median-J.csv").exists()
