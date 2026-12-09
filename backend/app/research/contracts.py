"""Stable wire contracts for research clients; additional provenance fields survive upgrades."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ResponseModel(BaseModel):
    model_config = ConfigDict(extra="allow", allow_inf_nan=False)


class Progress(ResponseModel):
    id: str
    name: str
    state: str
    stage: str
    counts: dict[str, int]
    total: int = Field(ge=0)
    created_at: datetime
    elapsed_seconds: float | None


class Preview(ResponseModel):
    nominal: int
    applicable: int
    inapplicable: int
    nominal_trials: int
    planned_trials: int
    configurations: list[dict]
    manifest: dict
    host: dict


class RecordPage(ResponseModel):
    total: int
    offset: int
    limit: int
    items: list[dict]


class AnalysisResult(ResponseModel):
    status: Literal["OK", "INSUFFICIENT_DATA"]
    coverage: dict
    target: str
    strata: list[dict]


class ModelTrainingResult(ResponseModel):
    status: Literal["TRAINED", "INSUFFICIENT_DATA"]


class Estimate(ResponseModel):
    predicted_energy_joules: float
    model_id: str
    target: str
    host_id: str
    warnings: list[str]
    evaluation: dict
    disclaimer: str


class ReportResult(ResponseModel):
    id: str
    campaign_id: str
    dataset_fingerprint: str
    coverage: dict
    tables: list[str]
    figures: list[dict]
