import itertools
import statistics
from collections import defaultdict
from pydantic import Field
from app.research.dataset import Selection, eligible, records
from app.research.design import (
    LANGUAGES,
    DEPLOYMENTS,
    LEVELS,
    WORKERS,
    PROFILES_BY_LANGUAGE,
)
from app.research.workloads import PORTS, PROFILES
from app.ml.predictor import CONFIG, Prediction, details, load_model, estimate


class Constraints(Selection):
    workload: str
    size: str
    languages: list[str] = list(LANGUAGES)
    deployments: list[str] = list(DEPLOYMENTS)
    optimizations: list[str] = list(LEVELS)
    concurrencies: list[int] = list(WORKERS)
    max_latency_ms: float | None = Field(None, gt=0)
    max_memory_mb: float | None = Field(None, gt=0)
    model_id: str | None = None


def recommendations(db, req):
    for choices, allowed in [
        (req.languages, LANGUAGES),
        (req.deployments, DEPLOYMENTS),
        (req.optimizations, LEVELS),
        (req.concurrencies, WORKERS),
    ]:
        if not choices or not set(choices) <= set(allowed):
            raise ValueError("Invalid allowed treatments")
    if req.workload not in PORTS or req.size not in PROFILES:
        raise ValueError("Unknown workload or size")
    groups = defaultdict(list)
    for r in eligible(records(db, req), req.target):
        groups[tuple(r[k] for k in CONFIG)].append(r)
    model = details(db, req.model_id) if req.model_id else None
    if model and (
        model["mode"] != "configuration"
        or model["target"] != req.target
        or model["training_request"]["campaign_id"] != req.campaign_id
        or (req.host_id and model["host_id"] != req.host_id)
    ):
        raise ValueError(
            "Choose a compatible configuration-only model from this campaign and target"
        )
    if model and model["stale"]:
        raise ValueError("Selected model is stale")
    pipeline = load_model(model) if model else None
    options = []
    for lang, opt, w, deploy in itertools.product(
        req.languages, req.optimizations, req.concurrencies, req.deployments
    ):
        if opt not in PROFILES_BY_LANGUAGE[lang]:
            continue
        key = (lang, req.workload, opt, w, deploy, req.size)
        g = groups.get(key, [])
        cfg = dict(zip(CONFIG, key))

        def median(k):
            vals = [r[k] for r in g if r.get(k) is not None]
            return statistics.median(vals) if vals else None

        if g:
            e = median(req.target)
            lat = median("execution_time_ms")
            mem = median("memory_mb")
            item = dict(
                **cfg,
                energy=e,
                execution_time_ms=lat,
                memory_mb=mem,
                work_per_joule=statistics.median(
                    r["completed_work_units"] / r[req.target] for r in g
                ),
                source="verified measurements",
                n=len(g),
                energy_range=[
                    min(r[req.target] for r in g),
                    max(r[req.target] for r in g),
                ],
            )
        elif model and req.max_latency_ms is None and req.max_memory_mb is None:
            p = estimate(pipeline, model, Prediction(model_id=req.model_id, **cfg))
            if p["warnings"]:
                continue
            item = dict(
                **cfg,
                energy=p["predicted_energy_joules"],
                execution_time_ms=None,
                memory_mb=None,
                work_per_joule=None,
                source="model estimate",
                n=0,
                evaluation=p["evaluation"],
            )
        else:
            continue
        if req.max_latency_ms is not None and (
            item["execution_time_ms"] is None
            or item["execution_time_ms"] > req.max_latency_ms
        ):
            continue
        if req.max_memory_mb is not None and (
            item["memory_mb"] is None or item["memory_mb"] > req.max_memory_mb
        ):
            continue
        options.append(item)

    def best(k, reverse=False):
        return next(
            iter(
                sorted(
                    (i for i in options if i[k] is not None),
                    key=lambda i: i[k],
                    reverse=reverse,
                )
            ),
            None,
        )

    paired = [i for i in options if i["execution_time_ms"] is not None]
    frontier = [
        i
        for i in paired
        if not any(
            j["energy"] <= i["energy"]
            and j["execution_time_ms"] <= i["execution_time_ms"]
            and (
                j["energy"] < i["energy"]
                or j["execution_time_ms"] < i["execution_time_ms"]
            )
            for j in paired
        )
    ]
    return dict(
        status="OK" if options else "INSUFFICIENT_DATA",
        target=req.target,
        lowest_energy=best("energy"),
        fastest=best("execution_time_ms"),
        lowest_memory=best("memory_mb"),
        highest_efficiency=best("work_per_joule", True),
        pareto=frontier,
        eligible=options,
    )
