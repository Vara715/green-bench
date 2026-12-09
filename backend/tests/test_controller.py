import pytest
from app.core.energy_monitor import EnergyMonitor
from app.core.runner import derived
from app.database.models import Campaign, Trial, BenchmarkRun
from app.research.controller import create, action, recover, summary
from app.research.design import Manifest


def test_meter(tmp_path):
    zone = tmp_path / "intel-rapl:0"
    zone.mkdir()
    (zone / "name").write_text("package-0")
    energy = zone / "energy_uj"
    (zone / "max_energy_range_uj").write_text("1000")
    energy.write_text("990")
    m = EnergyMonitor(tmp_path)
    m.start()
    energy.write_text("5")
    m.sample()
    energy.write_text("10")
    assert m.stop()["energy_joules"] == 20e-6
    energy.unlink()
    m.start()
    energy.write_text("2")
    assert m.stop()["energy_joules"] is None
    energy.write_text("400")
    m.start()
    energy.write_text("10")
    assert m.stop()["energy_joules"] is None
    assert derived(2, 10, 4, 3)["adjusted_energy_joules"] == -2
    assert derived(2, 10, 4, 1)["energy_efficiency"] == 5


def test_schedule_restart(db):
    cid = create(db, Manifest(repetitions=2, warmups=0))
    campaign = db.get(Campaign, cid)
    campaign.state = "RUNNING"
    first = db.query(Trial).filter_by(campaign_id=cid).first()
    first.state = "RUNNING"
    db.commit()
    recover()
    db.expire_all()
    assert summary(db, cid)["counts"]["INTERRUPTED"] == 1
    result = action(db, cid, "resume", background=False)
    assert result["state"] in ("PARTIAL", "SUCCESS"), result
    for t in db.query(Trial).filter_by(campaign_id=cid):
        r = db.get(BenchmarkRun, t.run_id)
        assert r.research["checksum_valid"] and r.execution_time_ms > 0
    with pytest.raises(ValueError):
        action(db, cid, "resume")


def test_cancel_and_confirmation(db):
    cid = create(db, Manifest(repetitions=60, concurrencies=[1, 2]))
    with pytest.raises(ValueError, match="confirmation"):
        action(db, cid, "start")
    assert action(db, cid, "cancel")["counts"] == {"CANCELLED": 120}


def test_reproduce_exported_schedule(db):
    from uuid import uuid4
    from app.database.models import Experiment

    m = Manifest(
        languages=["Python", "Rust"],
        workloads=["Sorting", "JSON Parsing"],
        concurrencies=[1, 4],
        repetitions=3,
    )
    first = create(db, m)
    exported = Manifest.model_validate(db.get(Campaign, first).manifest)
    exported.campaign_id = uuid4()
    second = create(db, exported)

    def schedule(cid):
        return [
            (e.treatment["fingerprint"], t.repetition, t.position)
            for t, e in db.query(Trial, Experiment)
            .join(Experiment)
            .filter(Trial.campaign_id == cid)
            .order_by(Trial.position)
        ]

    assert first != second and schedule(first) == schedule(second)
