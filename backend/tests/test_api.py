import io
import time
import zipfile
from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import SessionLocal
from app.database.models import Trial, BenchmarkRun


def test_api_pilot():
    with TestClient(app) as api:
        config = {
            "name": "API verification",
            "repetitions": 1,
            "warmups": 0,
            "idle_seconds": 0.05,
        }
        assert api.get("/api/health").status_code == 200
        assert api.get("/docs").status_code == 200
        assert (
            api.post("/api/campaigns/preview", json={"concurrencies": [99]}).status_code
            == 422
        )
        plan = api.post("/api/campaigns/preview", json=config).json()
        made = api.post("/api/campaigns", json=plan["manifest"])
        assert made.status_code == 201, made.text
        cid = made.json()["id"]
        sel = {"campaign_id": cid}
        assert api.post(f"/api/campaigns/{cid}/start").status_code == 200
        for _ in range(100):
            status = api.get(f"/api/campaigns/{cid}/progress").json()
            if status["state"] not in ("RUNNING", "PAUSING"):
                break
            time.sleep(0.05)
        assert status["state"] in ("PARTIAL", "SUCCESS"), status
        results = api.get("/api/results", params=sel).json()
        assert results["total"] == 1 and results["items"][0]["checksum_valid"]
        assert (
            api.get(
                "/api/dataset/export/json", params=dict(sel, language="Rust")
            ).json()
            == []
        )
        assert (
            api.get("/api/dataset/export/json", params=sel).json()[0]["data_source"]
            == "REAL"
        )
        assert (
            api.get("/api/dataset", params={"data_source": "DEMO DATA"}).json()["total"]
            == 300
        )
        assert (
            api.post("/api/predictions/train", json=sel).json()["status"]
            == "INSUFFICIENT_DATA"
        )
        assert api.post("/api/analysis/factorial", json=sel).status_code == 200
        assert len(api.post("/api/analysis/hypotheses", json=sel).json()) == 4
        report = api.post("/api/reports/generate", json=sel)
        assert report.status_code == 200, report.text
        archive = api.get(
            "/api/reports/" + report.json()["id"], params={"format": "zip"}
        )
        with zipfile.ZipFile(io.BytesIO(archive.content)) as z:
            assert {
                "dataset/manifest.json",
                "dataset/records.json",
                "report.md",
                "report.html",
                "captions.json",
            } <= set(z.namelist())
        assert (
            api.post(
                "/api/predictions/predict", json={"model_id": "missing"}
            ).status_code
            == 422
        )
        assert (
            api.get(
                "/api/results/compare", params=dict(sel, workload="Sorting")
            ).json()["comparison"][0]["execution_time_ms"]["n"]
            == 1
        )


def test_pause_resume_and_retry(monkeypatch):
    from app.core.runner import ToolchainUnavailable
    from app.research import controller

    with TestClient(app) as api:
        cid = api.post(
            "/api/campaigns",
            json={
                "repetitions": 3,
                "warmups": 0,
                "cooldown_seconds": 0.1,
                "idle_seconds": 0.05,
            },
        ).json()["id"]
        path = f"/api/campaigns/{cid}/"
        assert api.post(path + "start").status_code == 200
        assert api.post(path + "pause").status_code == 200
        for _ in range(80):
            if api.get(path + "progress").json()["state"] == "PAUSED":
                break
            time.sleep(0.05)
        with monkeypatch.context() as ctx:

            def unavailable(*args):
                raise ToolchainUnavailable("test runtime missing")

            ctx.setattr(controller, "prepare", unavailable)
            assert api.post(path + "resume").status_code == 200
            for _ in range(80):
                if api.get(path + "progress").json()["state"] in (
                    "PARTIAL",
                    "UNAVAILABLE",
                ):
                    break
                time.sleep(0.05)
        assert api.post(path + "retry").status_code == 200
        for _ in range(100):
            if api.get(path + "progress").json()["state"] not in ("RUNNING", "PAUSING"):
                break
            time.sleep(0.05)
        with SessionLocal() as db:
            trials = db.query(Trial).filter_by(campaign_id=cid).all()
            assert len(trials) == 3 and all(
                db.get(BenchmarkRun, t.run_id).research["checksum_valid"]
                for t in trials
            )
            assert (
                db.query(BenchmarkRun)
                .filter_by(experiment_id=trials[0].experiment_id, status="UNAVAILABLE")
                .count()
                > 0
            )


def test_import_source_isolation():
    with TestClient(app) as api:
        payload = {
            "name": "External fixture",
            "records": [
                {
                    "language": "Go",
                    "workload": "Sorting",
                    "deployment": "Native",
                    "optimization": "O2",
                    "concurrency": 1,
                    "status": "SUCCESS",
                    "source": "REAL",
                    "checksum_valid": True,
                    "raw_energy_joules": 1.0,
                }
            ],
        }
        assert api.post("/api/dataset/import", json=payload).json()["created"]
        assert not api.post("/api/dataset/import", json=payload).json()["created"]
        imported = api.get("/api/dataset", params={"data_source": "IMPORTED"}).json()[
            "items"
        ]
        assert (
            imported[0]["source"] == "IMPORTED"
            and imported[0]["checksum_valid"] is None
        )
        assert all(
            r["source"] != "IMPORTED" for r in api.get("/api/dataset").json()["items"]
        )
