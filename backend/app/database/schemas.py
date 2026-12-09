from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class BenchmarkRunBase(BaseModel):
    run_number: int
    execution_time_ms: float
    energy_joules: Optional[float] = None
    energy_available: bool = False
    data_source: str = "REAL MEASUREMENT"
    cpu_percent: float
    memory_mb: float
    throughput: float
    status: str = "SUCCESS"
    error_message: Optional[str] = None

class BenchmarkRunResponse(BenchmarkRunBase):
    id: int
    experiment_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ExperimentCreate(BaseModel):
    workload: str
    languages: List[str] = Field(..., min_length=1)
    deployment: str = "Native"
    optimization: str = "Default"
    concurrency: int = 1
    repetitions: int = 3

class ExperimentResponse(BaseModel):
    id: int
    workload: str
    language: str
    deployment: str
    optimization: str
    concurrency: int
    repetitions: int
    status: str
    created_at: datetime
    runs: List[BenchmarkRunResponse] = []

    class Config:
        from_attributes = True

class FlatResultResponse(BaseModel):
    run_id: int
    experiment_id: int
    workload: str
    language: str
    deployment: str
    optimization: str
    concurrency: int
    run_number: int
    execution_time_ms: float
    energy_joules: Optional[float] = None
    energy_available: bool
    data_source: str
    cpu_percent: float
    memory_mb: float
    throughput: float
    status: str
    error_message: Optional[str] = None
    created_at: datetime

class PredictionRequest(BaseModel):
    workload: str
    language: str
    deployment: str = "Native"
    optimization: str = "Default"
    concurrency: int = 1
    execution_time_ms: float
    cpu_percent: float
    memory_mb: float
    throughput: float

class PredictionResponse(BaseModel):
    predicted_energy_joules: float
    confidence_interval_low: float
    confidence_interval_high: float
    r2_score: float
    mae: float
    rmse: float
    samples_count: int
    disclaimer: str

class MLModelMetrics(BaseModel):
    mae: float
    rmse: float
    r2_score: float
    samples_count: int
    status: str
    features: List[str]

class DashboardStats(BaseModel):
    total_experiments: int
    total_runs: int
    workloads_tested: int
    languages_tested: int
    average_energy_joules: Optional[float] = None
    average_execution_time_ms: float
    energy_by_language: List[Dict[str, Any]]
    execution_time_by_language: List[Dict[str, Any]]
    energy_vs_time: List[Dict[str, Any]]
    resource_utilization: List[Dict[str, Any]]
    recent_experiments: List[Dict[str, Any]]
