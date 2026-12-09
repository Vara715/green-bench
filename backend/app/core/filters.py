"""Source restriction for historical MVP dashboard aggregates."""
from app.database.models import BenchmarkRun
DEMO="DEMO DATA"

def apply_source_filter(query,source):
    return query.filter(BenchmarkRun.data_source==(source or "REAL"))
