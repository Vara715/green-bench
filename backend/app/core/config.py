import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
BENCHMARKS_DIR = BASE_DIR / "benchmarks"
DATA_DIR = Path(os.environ.get("GREENBENCH_DATA", BASE_DIR / "data")).resolve()
DATA_DIR.mkdir(exist_ok=True, parents=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'greenbench.db'}")

DOCKERFILES_DIR = BASE_DIR / "docker"
