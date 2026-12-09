from fastapi import APIRouter
from typing import Dict, Any

from app.core.system_info import get_system_info

router = APIRouter(prefix="/api", tags=["System"])

@router.get("/health", response_model=Dict[str, str])
def health_check():
    return {
        "status": "healthy",
        "service": "GreenBench Empirical Energy Benchmarking Framework",
        "version": "1.0.0-mvp"
    }

@router.get("/system-info", response_model=Dict[str, Any])
def system_information():
    """
    Returns detected operating system, CPU model, core counts, RAM,
    toolchains (Python, Node.js, Go, Rust, Docker), and Intel RAPL status.
    """
    return get_system_info()
