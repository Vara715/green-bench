import numpy as np
from app.research.dataset import eligible
from app.research.statistics import analysis, hypotheses, describe


def rows():
    # Generated test fixture only; never persisted to the research database.
    rng = np.random.default_rng(32)
    return [
        dict(
            source="REAL",
            status="SUCCESS",
            checksum_valid=True,
            workload="Sorting",
            size="small",
            host_id="test",
            language=l,
            optimization="O2",
            concurrency=1,
            deployment="Native",
            fingerprint=l,
            run_id=i,
            adjusted_energy_joules=float(rng.normal(4 + j, 0.2)),
            execution_time_ms=50 + i,
        )
        for j, l in enumerate(["Rust", "Go", "Python"])
        for i in range(12)
    ]


def test_analysis():
    f = rows()
    report = analysis(f, "adjusted_energy_joules")
    assert report["strata"][0]["factorial"]["status"] == "OK"
    assert describe([1, 2, 3])["variance"] == 1
    assert len(hypotheses(f, "adjusted_energy_joules")) == 4
    assert analysis([], "raw_energy_joules")["status"] == "INSUFFICIENT_DATA"
    for change in [
        dict(source="DEMO DATA"),
        dict(checksum_valid=False),
        dict(status="FAILED"),
        dict(adjusted_energy_joules=None),
    ]:
        assert eligible([dict(f[0], **change)], "adjusted_energy_joules") == []


def test_each_preregistered_contrast_computes_on_matched_blocks():
    from itertools import product

    observations = []
    for lang, work, opt, c, d in product(
        ["Python", "Node.js", "Go", "Rust"],
        ["Matrix Multiplication", "File Processing", "Cryptographic Hashing"],
        ["O0", "O2"],
        [1, 2, 4, 8],
        ["Native", "Docker"],
    ):
        key = (lang, work, opt, c, d)
        value = (
            20
            + ["Python", "Node.js", "Go", "Rust"].index(lang) * 3
            + {1: 3, 2: 1, 4: 2, 8: 4}[c]
        )
        value -= (opt == "O2") * (3 if lang in ["Go", "Rust"] else 1)
        value += (d == "Docker") * (4 if work == "File Processing" else 1)
        observations.append(
            dict(
                language=lang,
                workload=work,
                optimization=opt,
                concurrency=c,
                deployment=d,
                status="SUCCESS",
                source="REAL",
                size="small",
                host_id="fixture",
                checksum_valid=True,
                raw_energy_joules=value,
                fingerprint=str(key),
            )
        )
    result = hypotheses(observations, "raw_energy_joules")
    assert all(
        r["n"] >= 5 and 0 <= r["p_value"] <= r["adjusted_p"] <= 1 for r in result
    )
    assert result[3]["contrasts"][1]["effect_joules"] == 3
