import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
BENCHMARKS_DIR = BASE_DIR / "benchmarks"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True, parents=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'greenbench.db'}")

# Options
SUPPORTED_WORKLOADS = [
    "Matrix Multiplication",
    "Sorting",
    "JSON Parsing",
    "Cryptographic Hashing",
    "File Processing"
]

SUPPORTED_LANGUAGES = ["Python", "Node.js", "Go", "Rust"]
SUPPORTED_DEPLOYMENTS = ["Native", "Docker"]
SUPPORTED_OPTIMIZATIONS = ["Default", "Optimized"]
SUPPORTED_CONCURRENCIES = [1, 2, 4, 8]
SUPPORTED_REPETITIONS = [1, 3, 5]
DEFAULT_REPETITIONS = 3

# Compiled-binary caches and container definitions
GO_BIN_DIR = DATA_DIR / "bin_go"
GO_BIN_DIR.mkdir(exist_ok=True, parents=True)
DOCKERFILES_DIR = BASE_DIR / "docker"
BENCH_TIMEOUT_SECONDS = 120
