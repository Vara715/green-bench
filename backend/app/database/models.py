from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey, Text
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
    stage = Column(String(50), nullable=True)          # PREPARING/EXECUTING/COLLECTING/SAVING/ANALYZING/DONE
    completed_runs = Column(Integer, nullable=False, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    runs = relationship("BenchmarkRun", back_populates="experiment", cascade="all, delete-orphan")

class BenchmarkRun(Base):
    __tablename__ = "benchmark_runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    experiment_id = Column(Integer, ForeignKey("experiments.id", ondelete="CASCADE"), nullable=False, index=True)
    run_number = Column(Integer, nullable=False)
    execution_time_ms = Column(Float, nullable=False)
    energy_joules = Column(Float, nullable=True)
    energy_available = Column(Boolean, nullable=False, default=False)
    data_source = Column(String(50), nullable=False, default="REAL MEASUREMENT") # REAL MEASUREMENT, DEMO DATA, UNAVAILABLE
    cpu_percent = Column(Float, nullable=False)
    memory_mb = Column(Float, nullable=False)
    throughput = Column(Float, nullable=False)
    status = Column(String(50), nullable=False, default="SUCCESS")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    experiment = relationship("Experiment", back_populates="runs")
