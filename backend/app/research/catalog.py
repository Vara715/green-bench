import tempfile
from app.core.runner import prepare, execute, ToolchainUnavailable
from app.core.system_info import get_system_info
from app.research.controller import lock_host
from app.research.design import PROFILES_BY_LANGUAGE, WORKERS, cells
from app.research.workloads import PORTS, SIZES, UNITS, fixture

DESCRIPTIONS = [
    "Dense square integer matrices, exact row-major product",
    "Sort unsigned bytes and merge all partitions",
    "Parse compact JSON arrays of 16 integers and emit decoded bytes",
    "Compute one independent SHA-256 per 256-byte block",
    "Write, read, XOR-transform, overwrite and re-read isolated 256-byte files",
]


def catalog():
    host = get_system_info()
    return dict(
        workloads=[
            dict(
                workload=w,
                key=k,
                purpose=d,
                sizes=dict(zip(("small", "standard", "large"), SIZES[k])),
                unit=UNITS[k],
                output="SHA-256 of the entire canonical output",
            )
            for (w, k), d in zip(PORTS.items(), DESCRIPTIONS)
        ],
        profiles=PROFILES_BY_LANGUAGE,
        workers=WORKERS,
        host=host,
    )


def validate_ports(m):
    if len(list(cells(m))) > 80 or m.sizes != ["small"]:
        raise ValueError(
            "Correctness tests accept up to 80 small-profile configurations"
        )
    results = []
    with lock_host():
        for cfg in cells(m):
            record = dict(configuration=cfg)
            if not cfg["applicable"]:
                record.update(status="INAPPLICABLE", reason=cfg["rationale"])
            else:
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        oracle = fixture(cfg["workload"], cfg["size"], cfg["seed"], tmp)
                        res = execute(prepare(cfg), cfg, oracle, tmp, m.timeout_seconds)
                        record.update(
                            status="SUCCESS",
                            checksum=res["output"]["output_checksum"],
                            workers=res["output"]["effective_workers"],
                        )
                except Exception as exc:
                    record.update(
                        status="UNAVAILABLE"
                        if isinstance(exc, ToolchainUnavailable)
                        else "FAILED",
                        reason=str(exc),
                    )
            results.append(record)
    return results
