"""Versioned experiment schema, bounded factor space and treatment identity."""

import hashlib
import itertools
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.research.workloads import PORTS, PROFILES

LANGUAGES = ("Python", "Node.js", "Go", "Rust")
LEVELS = ("O0", "O2", "O3")
WORKERS = (1, 2, 4, 8)
DEPLOYMENTS = ("Native", "Docker")
FACTORS = dict(
    languages=LANGUAGES,
    workloads=tuple(PORTS),
    optimizations=LEVELS,
    concurrencies=WORKERS,
    deployments=DEPLOYMENTS,
    sizes=PROFILES,
)
BOUNDARY = (
    "process launch through exit, including runtime, fixture read and container startup"
)
PROFILES_BY_LANGUAGE = {
    "Python": {
        "O0": ([], "CPython normal execution"),
        "O2": (["-O"], "Remove assertions and __debug__ branches"),
        "O3": (["-OO"], "Additionally remove docstrings"),
    },
    "Node.js": {"O0": (["--jitless"], "V8 JIT disabled"), "O2": ([], "Default V8 JIT")},
    "Go": {
        "O0": (
            ["-gcflags=-N -l"],
            "Disable optimization and inlining of benchmark package",
        ),
        "O2": ([], "Default optimizing Go compiler"),
    },
    "Rust": {
        level: (["-C", f"opt-level={level[1]}"], "rustc native optimization level")
        for level in LEVELS
    },
}


def fingerprint(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def git_commit():
    p = subprocess.run(
        ["git", "-C", str(Path(__file__).resolve().parents[3]), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    )
    return p.stdout.strip() or "unknown"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Manifest(Strict):
    schema_version: Literal[1] = 1
    dataset_schema_version: Literal[1] = 1
    campaign_id: UUID = Field(default_factory=uuid4)
    name: str = Field(default="Quick benchmark", min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    mode: Literal["quick", "custom", "pilot", "full"] = "quick"
    languages: list[str] = ["Python"]
    workloads: list[str] = ["Sorting"]
    optimizations: list[str] = ["O2"]
    concurrencies: list[int] = [1]
    deployments: list[str] = ["Native"]
    sizes: list[str] = ["small"]
    repetitions: int = Field(3, ge=1, le=100)
    seed: int = Field(42, ge=0, le=2**31 - 1)
    warmups: int = Field(1, ge=0, le=10)
    cooldown_seconds: float = Field(0, ge=0, le=300)
    idle_windows: int = Field(3, ge=2, le=30)
    idle_seconds: float = Field(1, ge=0.05, le=60)
    timeout_seconds: int = Field(120, ge=1, le=900)
    require_energy: bool = False
    min_disk_mb: int = Field(100, ge=1, le=100000)
    max_temperature_c: float = Field(85, ge=30, le=110)
    background_warning_percent: float = Field(25, ge=0, le=100)
    affinity: list[int] = Field(default_factory=list, max_length=256)
    measurement_boundary: Literal[BOUNDARY] = BOUNDARY
    git_commit: str = Field(default_factory=git_commit, max_length=128)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @model_validator(mode="after")
    def validate_design(self):
        if self.mode == "full":
            for field, choices in FACTORS.items():
                if field != "sizes":
                    if field in self.model_fields_set and set(
                        getattr(self, field)
                    ) != set(choices):
                        raise ValueError(f"Full campaign requires all {field}")
                    setattr(self, field, list(choices))
            if "repetitions" not in self.model_fields_set:
                self.repetitions = 30
        for field, allowed in FACTORS.items():
            values = getattr(self, field)
            if (
                not values
                or len(set(values)) != len(values)
                or any(v not in allowed for v in values)
            ):
                raise ValueError(f"Invalid or duplicate {field}")
        if any(i < 0 for i in self.affinity):
            raise ValueError("Affinity requires non-negative CPU identifiers")
        return self


def cells(manifest):
    for lang, work, opt, workers, deploy, size in itertools.product(
        *(getattr(manifest, k) for k in FACTORS)
    ):
        profile = PROFILES_BY_LANGUAGE[lang].get(opt)
        config = dict(
            language=lang,
            workload=work,
            optimization=opt,
            concurrency=workers,
            deployment=deploy,
            size=size,
        )
        config.update(
            seed=manifest.seed, protocol=1, flags=profile[0] if profile else None
        )
        yield dict(
            **config,
            fingerprint=fingerprint(config),
            applicable=bool(profile),
            rationale=profile[1]
            if profile
            else f"No distinct supported {opt} treatment for {lang}",
        )


def preview(manifest):
    configs = list(cells(manifest))
    applicable = sum(c["applicable"] for c in configs)
    return dict(
        nominal=len(configs),
        applicable=applicable,
        inapplicable=len(configs) - applicable,
        nominal_trials=len(configs) * manifest.repetitions,
        planned_trials=applicable * manifest.repetitions,
        configurations=configs,
    )
