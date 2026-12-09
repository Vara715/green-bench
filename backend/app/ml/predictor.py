import numpy as np
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from sklearn.linear_model import LinearRegression
from sklearn.feature_extraction import DictVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from app.database.models import Experiment, BenchmarkRun
from app.core.filters import apply_source_filter

FEATURES = ["language", "workload", "deployment", "optimization",
            "concurrency", "execution_time_ms", "cpu_percent", "memory_mb", "throughput"]
MIN_SAMPLES = 10          # below this no evaluation is attempted
PROTOTYPE_BELOW = 100     # below this the model is explicitly flagged as a prototype
DISCLAIMER = "Prediction is an estimate based on the available benchmark dataset."


class EnergyPredictor:
    """
    Baseline energy model: DictVectorizer (one-hot categoricals) -> StandardScaler -> LinearRegression.
    Target: energy_joules.

    Evaluation is NOT done on the training data: MAE/RMSE/R2 come from 5-fold GroupKFold
    cross-validation grouped by experiment, so repetitions of the same configuration never sit
    in both the training and the validation fold. The final model is then fitted on all samples.
    """

    def __init__(self):
        self.pipeline: Optional[Pipeline] = None
        self.trained_on: Optional[str] = None
        self.metrics: Dict[str, Any] = self._empty("NOT_TRAINED")

    def _empty(self, status: str, n: int = 0, msg: str = "") -> Dict[str, Any]:
        return {
            "mae": None, "rmse": None, "r2_score": None, "samples_count": n,
            "status": status, "features": FEATURES, "is_prototype": True,
            "evaluation": "none", "data_source": None,
            "disclaimer": msg or DISCLAIMER,
        }

    @staticmethod
    def _feature_dict(exp: Experiment, run: BenchmarkRun) -> Dict[str, Any]:
        return {
            "language": str(exp.language), "workload": str(exp.workload),
            "deployment": str(exp.deployment), "optimization": str(exp.optimization),
            "concurrency": float(exp.concurrency),
            "execution_time_ms": float(run.execution_time_ms), "cpu_percent": float(run.cpu_percent),
            "memory_mb": float(run.memory_mb), "throughput": float(run.throughput),
        }

    @staticmethod
    def _pipeline() -> Pipeline:
        return Pipeline([
            ("vectorizer", DictVectorizer(sparse=False)),
            ("scaler", StandardScaler()),
            ("regressor", LinearRegression()),
        ])

    def train(self, db: Session, source: Optional[str] = None) -> Dict[str, Any]:
        q = (
            db.query(BenchmarkRun, Experiment)
            .join(Experiment, BenchmarkRun.experiment_id == Experiment.id)
            .filter(BenchmarkRun.status == "SUCCESS",
                    BenchmarkRun.energy_joules.isnot(None),
                    BenchmarkRun.energy_joules > 0)
        )
        rows = apply_source_filter(q, source).all()
        label = (source or "ALL").upper()
        n = len(rows)
        self.pipeline = None
        self.trained_on = label

        if n < MIN_SAMPLES:
            self.metrics = self._empty(
                "INSUFFICIENT_DATA", n,
                f"Only {n} sample(s) with measured energy for source '{label}' (need at least {MIN_SAMPLES}). "
                "The model is a prototype and has not been trained. Hardware energy readings require Intel RAPL.")
            self.metrics["data_source"] = label
            return self.metrics

        X = [self._feature_dict(e, r) for r, e in rows]
        y = np.array([float(r.energy_joules) for r, _ in rows])
        groups = np.array([e.id for _, e in rows])
        n_groups = len(set(groups.tolist()))

        mae = rmse = r2 = None
        evaluation = "none"
        if n_groups >= 3:
            folds = min(5, n_groups)
            pred = cross_val_predict(self._pipeline(), X, y, cv=GroupKFold(n_splits=folds), groups=groups)
            mae = float(mean_absolute_error(y, pred))
            rmse = float(np.sqrt(mean_squared_error(y, pred)))
            r2 = float(r2_score(y, pred))
            evaluation = f"{folds}-fold GroupKFold cross-validation (grouped by experiment)"

        self.pipeline = self._pipeline().fit(X, y)
        in_sample_r2 = float(r2_score(y, self.pipeline.predict(X)))

        demo_note = " Trained on seeded DEMO DATA: metrics describe the synthetic generator, not real hardware." \
            if label == "DEMO DATA" else ""
        proto = n < PROTOTYPE_BELOW
        self.metrics = {
            "mae": round(mae, 3) if mae is not None else None,
            "rmse": round(rmse, 3) if rmse is not None else None,
            "r2_score": round(r2, 4) if r2 is not None else None,
            "train_r2": round(in_sample_r2, 4),
            "samples_count": n,
            "experiments_count": n_groups,
            "status": "TRAINED",
            "features": FEATURES,
            "is_prototype": proto,
            "evaluation": evaluation,
            "data_source": label,
            "disclaimer": DISCLAIMER + (" Small dataset: prototype model." if proto else "") + demo_note,
        }
        return self.metrics

    def predict(self, features: Dict[str, Any], db: Session, source: Optional[str] = None) -> Dict[str, Any]:
        if self.pipeline is None or (source and (source or "").upper() != self.trained_on):
            self.train(db, source)
        if self.pipeline is None:
            return {**{k: self.metrics.get(k) for k in ("r2_score", "mae", "rmse", "samples_count")},
                    "predicted_energy_joules": None, "confidence_interval_low": None,
                    "confidence_interval_high": None, "status": self.metrics["status"],
                    "data_source": self.trained_on, "is_prototype": True,
                    "disclaimer": self.metrics["disclaimer"]}

        x = {
            "language": str(features["language"]), "workload": str(features["workload"]),
            "deployment": str(features.get("deployment", "Native")),
            "optimization": str(features.get("optimization", "Default")),
            "concurrency": float(features.get("concurrency", 1)),
            "execution_time_ms": float(features["execution_time_ms"]),
            "cpu_percent": float(features["cpu_percent"]),
            "memory_mb": float(features["memory_mb"]),
            "throughput": float(features["throughput"]),
        }
        raw = float(self.pipeline.predict([x])[0])
        value = max(0.0, round(raw, 2))
        mae = self.metrics.get("mae")
        # +/- MAE band: a typical-error indicator from cross-validation, NOT a statistical confidence interval
        low = max(0.0, round(value - mae, 2)) if mae is not None else None
        high = round(value + mae, 2) if mae is not None else None
        return {
            "predicted_energy_joules": value,
            "confidence_interval_low": low,
            "confidence_interval_high": high,
            "r2_score": self.metrics.get("r2_score"),
            "mae": mae,
            "rmse": self.metrics.get("rmse"),
            "samples_count": self.metrics.get("samples_count", 0),
            "status": self.metrics["status"],
            "data_source": self.trained_on,
            "is_prototype": self.metrics.get("is_prototype", True),
            "clamped_to_zero": raw < 0,
            "disclaimer": self.metrics["disclaimer"],
        }


predictor = EnergyPredictor()
