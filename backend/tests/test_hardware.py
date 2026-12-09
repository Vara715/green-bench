"""Physical smoke tests. A skipped device cannot support an accuracy claim."""

import pytest
from app.core.energy_monitor import EnergyMonitor
from app.core.runner import execute, prepare
from app.core.system_info import get_system_info
from app.research.controller import calibrate, host_profile
from app.research.design import Manifest, cells
from app.research.lease import lock_host
from app.research.workloads import fixture


def test_physical_package_pilot(db, tmp_path):
    if not EnergyMonitor().is_supported:
        pytest.skip("Missing or unreadable package energy_uj counter")
    config = next(cells(Manifest()))
    oracle = fixture(config["workload"], "small", config["seed"], tmp_path)
    with lock_host():
        idle = calibrate(db, 3, 0.2, host_profile())
        assert idle["mean_watts"] is not None
        run = execute(
            prepare(config), config, oracle, tmp_path, idle=idle["mean_watts"]
        )
    assert run["checksum_valid"] and run["raw_energy_joules"] is not None


def test_docker_pilot(tmp_path):
    if not get_system_info()["docker_available"]:
        pytest.skip("Docker server unavailable to this account")
    with lock_host():
        for config in cells(
            Manifest(
                languages=["Python", "Node.js", "Go", "Rust"], deployments=["Docker"]
            )
        ):
            folder = tmp_path / config["language"]
            folder.mkdir()
            oracle = fixture(config["workload"], "small", config["seed"], folder)
            build = prepare(config)
            assert build["image_digest"].startswith("sha256:")
            assert execute(build, config, oracle, folder)["checksum_valid"]
