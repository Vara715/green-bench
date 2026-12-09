import shutil
import pytest
from app.core.runner import prepare, execute
from app.research.workloads import PORTS, fixture, verify
from app.research.design import Manifest, preview, cells


@pytest.mark.parametrize("language", ["Python", "Node.js", "Go", "Rust"])
@pytest.mark.parametrize("workload", PORTS)
def test_ports(tmp_path, language, workload):
    program = {"Python": "python", "Node.js": "node", "Go": "go", "Rust": "rustc"}[
        language
    ]
    if not shutil.which(program):
        pytest.skip(f"{program} unavailable")
    config = next(cells(Manifest(languages=[language], workloads=[workload])))
    oracle = fixture(workload, "small", 42, tmp_path)
    build = prepare(config)
    for workers in (1, 2, 4, 8):
        result = execute(build, dict(config, concurrency=workers), oracle, tmp_path)
        assert result["checksum_valid"] and result["duration_seconds"] > 0
        assert result["output"]["effective_workers"] == workers


def test_full():
    design = preview(Manifest(mode="full"))
    assert (design["nominal"], design["nominal_trials"], design["inapplicable"]) == (
        480,
        14400,
        80,
    )
    with pytest.raises(ValueError):
        Manifest(concurrencies=[0])
    with pytest.raises(ValueError):
        verify({}, {"seed": 4}, 1)


def test_failed_validation_preserves_observed_output(tmp_path):
    from app.core.runner import BenchmarkFailure

    cfg = next(cells(Manifest(warmups=0)))
    oracle = fixture(cfg["workload"], cfg["size"], cfg["seed"], tmp_path)
    with pytest.raises(BenchmarkFailure) as exc:
        execute(
            prepare(cfg),
            cfg,
            dict(oracle, output_checksum="wrong-test-checksum"),
            tmp_path,
        )
    result = exc.value.metrics
    assert (
        not result["checksum_valid"]
        and result["output"]["output_checksum"] == oracle["output_checksum"]
    )
    assert result["execution_time_ms"] > 0 and result["throughput"] is None
    assert [p.name for p in tmp_path.iterdir()] == ["input.bin"]


@pytest.mark.parametrize(
    "language,level",
    [(l, o) for l in ("Python", "Rust", "Go", "Node.js") for o in ("O0", "O3")],
)
def test_runtime_profiles(tmp_path, language, level):
    config = next(cells(Manifest(languages=[language], optimizations=[level])))
    if not config["applicable"]:
        with pytest.raises(ValueError, match="inapplicable"):
            prepare(config)
        return
    if not shutil.which(
        {"Python": "python", "Rust": "rustc", "Go": "go", "Node.js": "node"}[language]
    ):
        pytest.skip(f"{language} unavailable")
    oracle = fixture(config["workload"], "small", config["seed"], tmp_path)
    assert execute(prepare(config), config, oracle, tmp_path)["checksum_valid"]
