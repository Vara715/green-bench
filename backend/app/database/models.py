from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database.connection import Base


class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    workload = Column(String(100), nullable=False, index=True)
    language = Column(String(50), nullable=False, index=True)
    deployment = Column(String(50), nullable=False, default="Native")
    optimization = Column(String(50), nullable=False, default="Default")
    concurrency = Column(Integer, nullable=False, default=1)
    repetitions = Column(Integer, nullable=False, default=3)
    status = Column(String(50), nullable=False, default="PENDING")
    system_info_snapshot = Column(Text, nullable=True)
    # Live progress (real, written by the background runner)
    stage = Column(
        String(50), nullable=True
    )  # PREPARING/EXECUTING/COLLECTING/SAVING/ANALYZING/DONE
    completed_runs = Column(Integer, nullable=False, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), index=True
    )

    campaign_id = Column(String, ForeignKey("campaigns.id"), index=True)
    treatment = Column(JSON)

    runs = relationship(
        "BenchmarkRun", back_populates="experiment", cascade="all, delete-orphan"
    )


class BenchmarkRun(Base):
    __tablename__ = "benchmark_runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    experiment_id = Column(
        Integer,
        ForeignKey("experiments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    run_number = Column(Integer, nullable=False)
    execution_time_ms = Column(Float, nullable=True)
    energy_joules = Column(Float, nullable=True)
    energy_available = Column(Boolean, nullable=False, default=False)
    data_source = Column(
        String(50), nullable=False, default="REAL MEASUREMENT"
    )  # REAL MEASUREMENT, DEMO DATA, UNAVAILABLE
    cpu_percent = Column(Float, nullable=True)
    memory_mb = Column(Float, nullable=True)
    throughput = Column(Float, nullable=True)
    status = Column(String(50), nullable=False, default="SUCCESS")
    error_message = Column(Text, nullable=True)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), index=True
    )

    research = Column(JSON)

    experiment = relationship("Experiment", back_populates="runs")


class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(String, primary_key=True)
    manifest = Column(JSON, nullable=False)
    host = Column(JSON)
    state = Column(String, nullable=False, default="READY")
    stage = Column(String, default="Scheduled")
    started = Column(DateTime)
    finished = Column(DateTime)
    error = Column(Text)
    calibration_id = Column(String)


class Trial(Base):
    __tablename__ = "scheduled_trials"
    id = Column(Integer, primary_key=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=False, index=True)
    experiment_id = Column(
        Integer, ForeignKey("experiments.id"), nullable=False, index=True
    )
    repetition = Column(Integer, nullable=False)
    position = Column(Integer, nullable=False)
    state = Column(String, nullable=False, index=True)
    run_id = Column(Integer, ForeignKey("benchmark_runs.id"))
    reason = Column(Text)
    __table_args__ = (
        UniqueConstraint("campaign_id", "position"),
        UniqueConstraint("experiment_id", "repetition"),
    )


class Calibration(Base):
    __tablename__ = "calibrations"
    id = Column(String, primary_key=True)
    details = Column(JSON, nullable=False)


class ResearchArtifact(Base):
    __tablename__ = "research_artifacts"
    id = Column(String, primary_key=True)
    kind = Column(String, nullable=False, index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=False)
    details = Column(JSON, nullable=False)


class ImportBatch(Base):
    __tablename__ = "imported_datasets"
    digest = Column(String(64), primary_key=True)
    name = Column(String(120), nullable=False)
    created_at = Column(
        DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    records = Column(JSON, nullable=False)
