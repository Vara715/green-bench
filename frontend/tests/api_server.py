"""Isolated local API process for browser integration tests."""

import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

backend = Path(__file__).resolve().parents[2] / "backend"
with tempfile.TemporaryDirectory(prefix="greenbench-browser-") as storage:
    env = {
        **os.environ,
        "GREENBENCH_DATA": storage,
        "DATABASE_URL": f"sqlite:///{storage}/research.sqlite",
    }
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "18631",
        ],
        cwd=backend,
        env=env,
    )
    signal.signal(signal.SIGTERM, lambda *_: proc.terminate())
    try:
        sys.exit(proc.wait())
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()
