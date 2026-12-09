"""Shared data-source filtering so demo and live data are never silently mixed."""
from app.database.models import BenchmarkRun

DEMO = "DEMO DATA"

def apply_source_filter(query, source):
    """
    source: None/"ALL" -> no filter
            "LIVE"     -> everything that is NOT seeded demo data
            other      -> exact match on BenchmarkRun.data_source
    """
    if not source or source.upper() == "ALL":
        return query
    if source.upper() == "LIVE":
        return query.filter(BenchmarkRun.data_source != DEMO)
    return query.filter(BenchmarkRun.data_source == source)
