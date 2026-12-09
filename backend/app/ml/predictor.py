"""Campaign-scoped grouped model selection and local, digest-checked inference."""

import hashlib
import time
from typing import Literal
from uuid import uuid4
import joblib
import numpy as np
import pandas as pd
import sklearn
from pydantic import Field
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    median_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from app.core.config import DATA_DIR
from app.core.runner import validate_config
from app.database.models import ResearchArtifact
from app.research.controller import now
from app.research.dataset import Selection, eligible, records
from app.research.design import Strict, fingerprint

CONFIG = ["language", "workload", "optimization", "concurrency", "deployment", "size"]
RUNTIME = ["execution_time_ms", "cpu_percent", "memory_mb", "throughput"]
CANDIDATES = ("mean", "language_mean", "linear", "forest", "boost")
NOTICE = "Prediction is an estimate based on the available benchmark dataset and its experimental conditions."


class Training(Selection):
    mode: Literal["both", "configuration", "runtime"] = "both"
    candidate: Literal["all", "linear", "forest", "boost"] = "all"
    seed: int = Field(42, ge=0, le=2**31 - 1)
    additional_campaign_ids: list[str] = Field(default_factory=list, max_length=32)
    folds: int = Field(3, ge=2, le=5)


class Prediction(Strict):
    model_id: str
    language: str
    workload: str
    optimization: str
    concurrency: int
    deployment: str
    size: Literal["small", "standard", "large"]
    execution_time_ms: float | None = Field(None, gt=0)
    cpu_percent: float | None = Field(None, ge=0)
    memory_mb: float | None = Field(None, gt=0)
    throughput: float | None = Field(None, gt=0)


class LanguageMean(RegressorMixin, BaseEstimator):
    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        self.means_ = (
            pd.Series(np.array(y)).groupby(X.language.to_numpy()).mean().to_dict()
        )
        self.fitted_ = True
        return self

    def predict(self, X):
        return X.language.map(self.means_).fillna(self.mean_).to_numpy()


def pipeline(name, features, seed):
    cat = [k for k in features if k in CONFIG and k != "concurrency"]
    num = [k for k in features if k not in cat]
    if name == "language_mean":
        return Pipeline([("model", LanguageMean())]), {}
    if name == "mean":
        return Pipeline([("model", DummyRegressor())]), {}
    reg = {
        "linear": LinearRegression(),
        "forest": RandomForestRegressor(n_estimators=32, random_state=seed, n_jobs=1),
        "boost": GradientBoostingRegressor(n_estimators=40, random_state=seed),
    }[name]
    prep = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat),
            ("num", StandardScaler(), num),
        ]
    )
    return Pipeline([("encode", prep), ("model", reg)]), (
        {"model__max_depth": [2, 4]} if name != "linear" else {}
    )


def score(y, p):
    return dict(
        mae=float(mean_absolute_error(y, p)),
        rmse=float(np.sqrt(mean_squared_error(y, p))),
        r2=float(r2_score(y, p)) if len(y) > 1 and np.ptp(y) > 0 else None,
        median_absolute_error=float(median_absolute_error(y, p)),
    )


def data_rows(rows, request):
    required = CONFIG + (RUNTIME if request.mode in ("both", "runtime") else [])
    return [
        r
        for r in eligible(rows, request.target)
        if all(r.get(k) is not None for k in required)
    ]


def training_rows(db, req):
    ids = [req.campaign_id, *req.additional_campaign_ids]
    if len(ids) != len(set(ids)):
        raise ValueError("Select each training campaign once")
    rows = [
        r
        for cid in ids
        for r in data_rows(
            records(db, req.model_copy(update={"campaign_id": cid})), req
        )
    ]
    if (
        len({r["host_id"] for r in rows}) > 1
        or len({r.get("software_sha256") for r in rows}) > 1
    ):
        raise ValueError("Training requires a common host and software scope")
    builds = {}
    for r in rows:
        key = (r["language"], r["workload"], r["optimization"], r["deployment"])
        treatment = (
            r.get("build_key"),
            r.get("runtime_version"),
            r.get("image_digest"),
        )
        if key in builds and builds[key] != treatment:
            raise ValueError("Runtime or build changed across the selected campaigns")
        builds[key] = treatment
    return rows


def signature(rows, req):
    return fingerprint(
        sorted(
            (
                [
                    r["run_id"],
                    r["fingerprint"],
                    r[req.target],
                    *[r.get(k) for k in CONFIG + RUNTIME],
                ]
                for r in rows
            ),
            key=lambda r: r[0],
        )
    )


def splits(groups, seed):
    if len(set(groups)) >= 10:
        return next(
            GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(
                groups, groups=groups
            )
        )
    return np.arange(len(groups)), np.array([], dtype=int)


def train(db, req):
    rows = training_rows(db, req)
    # Group even distinct seeds of the same represented treatment together.
    groups = np.array([fingerprint([r[k] for k in CONFIG]) for r in rows])
    n = len(set(groups))
    if n < 6:
        return dict(
            status="INSUFFICIENT_DATA",
            samples=len(rows),
            groups=n,
            reason="At least six independent verified configurations with positive target energy required",
        )
    if len({r["host_id"] for r in rows}) != 1:
        raise ValueError("Choose one host")
    frame = pd.DataFrame(rows)
    y = frame[req.target].to_numpy()
    dev, test = splits(groups, req.seed)
    outer = list(
        GroupKFold(n_splits=min(req.folds, len(set(groups[dev])))).split(
            dev, groups=groups[dev]
        )
    )
    ids = []
    for mode in ["configuration", "runtime"] if req.mode == "both" else [req.mode]:
        started = time.perf_counter()
        features = CONFIG + (RUNTIME if mode == "runtime" else [])
        X = frame[features]
        names = (
            CANDIDATES
            if req.candidate == "all"
            else ["mean", "language_mean", req.candidate]
        )
        results = {}
        predictions = {}

        def fit(name, idx):
            base, grid = pipeline(name, features, req.seed)
            if grid:
                search = GridSearchCV(
                    base,
                    grid,
                    cv=GroupKFold(min(req.folds, len(set(groups[idx])))),
                    scoring="neg_mean_absolute_error",
                    error_score="raise",
                )
                search.fit(X.iloc[idx], y[idx], groups=groups[idx])
                return search.best_estimator_, search.best_params_
            return base.fit(X.iloc[idx], y[idx]), {}

        for name in names:
            pred = np.empty(len(dev))
            for tr, va in outer:
                model, _ = fit(name, dev[tr])
                pred[va] = model.predict(X.iloc[dev[va]])
            results[name] = score(y[dev], pred)
            predictions[name] = pred
        winner = min(results, key=lambda name: results[name]["mae"])
        model, params = fit(winner, dev)
        idx = test if len(test) else dev
        ts = time.perf_counter()
        pred = model.predict(X.iloc[idx]) if len(test) else predictions[winner]
        inference = time.perf_counter() - ts
        evaluation = score(y[idx], pred)
        heldout = {}
        for name in names:
            if len(test):
                other, _ = fit(name, dev)
                heldout[name] = score(y[test], other.predict(X.iloc[test]))
        importance = {}
        dependence = {}
        if len(test):
            imp = permutation_importance(
                model,
                X.iloc[test],
                y[test],
                n_repeats=4,
                random_state=req.seed,
                scoring="neg_mean_absolute_error",
            )
            importance = dict(zip(features, imp.importances_mean.tolist()))
            for k in features:
                vals = X.iloc[dev][k].unique()
                if len(vals) > 8:
                    vals = np.quantile(vals, np.linspace(0, 1, 8))
                dependence[k] = [
                    dict(
                        value=v.item() if hasattr(v, "item") else v,
                        energy=float(
                            model.predict(X.iloc[test].assign(**{k: v})).mean()
                        ),
                    )
                    for v in vals
                ]
        folder = DATA_DIR / "models"
        folder.mkdir(mode=0o700, exist_ok=True)
        mid = uuid4().hex
        path = folder / (mid + ".joblib")
        joblib.dump(model, path)
        metrics = dict(
            id=mid,
            mode=mode,
            winner=winner,
            feature_schema=features,
            hyperparameters=params,
            data_source="REAL",
            target=req.target,
            host_id=rows[0]["host_id"],
            training_request=req.model_dump(),
            dataset_fingerprint=signature(rows, req),
            artifact_digest=hashlib.sha256(path.read_bytes()).hexdigest(),
            timestamp=now().isoformat(),
            samples=len(rows),
            groups=n,
            validation="Nested grouped CV; untouched grouped test"
            if len(test)
            else "Grouped CV only; selection may bias the reported error",
            selected_by="lowest outer-fold MAE",
            comparison=results,
            heldout_comparison=heldout,
            evaluation=evaluation,
            eval_groups=sorted(set(groups[idx].tolist())),
            training_groups=sorted(set(groups[dev].tolist())),
            importance=importance,
            partial_dependence=dependence,
            actual=y[idx].tolist(),
            predicted=pred.tolist(),
            residuals=(y[idx] - pred).tolist(),
            coverage={
                k: sorted(X.iloc[dev][k].unique().tolist())
                if k in CONFIG
                else [float(X.iloc[dev][k].min()), float(X.iloc[dev][k].max())]
                for k in features
            },
            per_workload={
                w: score(y[idx][mask], pred[mask])
                for w in set(frame.workload.iloc[idx])
                if (mask := (frame.workload.iloc[idx] == w).to_numpy()).sum() > 1
            },
            training_seconds=time.perf_counter() - started,
            inference_seconds=inference,
            versions=dict(
                sklearn=sklearn.__version__,
                numpy=np.__version__,
                pandas=pd.__version__,
                joblib=joblib.__version__,
            ),
        )
        if "encode" in model.named_steps and hasattr(
            model["model"], "feature_importances_"
        ):
            metrics["tree_importance"] = dict(
                zip(
                    model["encode"].get_feature_names_out().tolist(),
                    model["model"].feature_importances_.tolist(),
                )
            )
        baseline = (heldout or results)["language_mean"]["mae"]
        metrics["improves_language_mean"] = evaluation["mae"] < baseline
        db.add(
            ResearchArtifact(
                id=mid, kind="model", campaign_id=req.campaign_id, details=metrics
            )
        )
        ids.append(metrics)
    db.commit()
    return dict(
        status="TRAINED",
        models=ids,
        runtime_improves_mae=ids[1]["evaluation"]["mae"] < ids[0]["evaluation"]["mae"]
        if len(ids) == 2
        else None,
    )


def details(db, mid):
    art = db.get(ResearchArtifact, mid)
    if not art or art.kind != "model":
        raise KeyError("Unknown model")
    m = art.details
    req = Training(**m["training_request"])
    return dict(
        m,
        stale=m["dataset_fingerprint"] != signature(training_rows(db, req), req),
    )


def predict(db, request):
    m = details(db, request.model_id)
    if m["stale"]:
        raise ValueError("Dataset changed; retrain before prediction")
    return estimate(load_model(m), m, request)


def load_model(m):
    path = DATA_DIR / "models" / (m["id"] + ".joblib")
    if (
        path.is_symlink()
        or not path.is_file()
        or hashlib.sha256(path.read_bytes()).hexdigest() != m["artifact_digest"]
    ):
        raise ValueError("Missing or changed local model artifact")
    return joblib.load(path)


def estimate(pipeline, m, request):
    data = request.model_dump()
    validate_config(
        *(
            data[k]
            for k in (
                "language",
                "workload",
                "deployment",
                "optimization",
                "concurrency",
            )
        )
    )
    fields = m["feature_schema"]
    if any(data[k] is None for k in fields):
        raise ValueError("Supply all runtime features required by this model")
    warnings = []
    for k in fields:
        values = m["coverage"][k]
        if (k in CONFIG and data[k] not in values) or (
            k in RUNTIME and not values[0] <= data[k] <= values[1]
        ):
            warnings.append(k + " outside training coverage")
    pred = float(pipeline.predict(pd.DataFrame([{k: data[k] for k in fields}]))[0])
    if pred <= 0:
        warnings.append("Model produced a nonphysical estimate")
    return dict(
        predicted_energy_joules=pred,
        model_id=m["id"],
        target=m["target"],
        host_id=m["host_id"],
        data_source="REAL",
        evaluation=m["evaluation"],
        warnings=warnings,
        disclaimer=NOTICE,
    )
