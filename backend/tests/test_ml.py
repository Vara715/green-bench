import pytest
from app.research.controller import create
from app.research.design import Manifest
from app.ml import predictor as ml


def test_grouped_models(db, monkeypatch):
    cid = create(db, Manifest())
    rows = [
        dict(
            run_id=i * 2 + r,
            fingerprint=str(i),
            checksum_valid=True,
            source="REAL",
            status="SUCCESS",
            host_id="fixture",
            workload="Sorting",
            size="small",
            language=("Go", "Rust", "Python")[i % 3],
            deployment="Native",
            optimization="O2",
            concurrency=(1, 2, 4, 8)[i % 4],
            adjusted_energy_joules=1 + i + r / 100,
            execution_time_ms=10 + i,
            cpu_percent=50,
            memory_mb=12,
            throughput=40,
        )
        for i in range(12)
        for r in range(2)
    ]
    monkeypatch.setattr(ml, "records", lambda db, req: rows)
    req = ml.Training(campaign_id=cid, folds=2)
    models = ml.train(db, req)["models"]
    assert len(models) == 2 and models[0]["eval_groups"] == models[1]["eval_groups"]
    for m in models:
        assert not set(m["eval_groups"]) & set(m["training_groups"])
        p = ml.Prediction(
            model_id=m["id"], **{k: rows[0][k] for k in m["feature_schema"]}
        )
        assert ml.predict(db, p)["predicted_energy_joules"] is not None
    rows.pop()
    with pytest.raises(ValueError, match="retrain"):
        ml.predict(db, p)
    for r in rows:
        r["source"] = "DEMO DATA"
    assert ml.train(db, req)["status"] == "INSUFFICIENT_DATA"
