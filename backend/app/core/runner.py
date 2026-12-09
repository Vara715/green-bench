"""
Benchmark runner.

Only the predefined programs in app/benchmarks/<language>/ (or their Docker images)
can be executed. The workload/language/optimization values are validated against
whitelists, and commands are built as argument lists (never through a shell from
user input).
"""
import os
import sys
import time
import json
import shutil
import subprocess
import psutil
from pathlib import Path
from typing import Dict, Any, List, Optional

from app.core.config import (
    BENCHMARKS_DIR, DATA_DIR, GO_BIN_DIR, DOCKERFILES_DIR, BENCH_TIMEOUT_SECONDS,
    SUPPORTED_WORKLOADS, SUPPORTED_LANGUAGES, SUPPORTED_DEPLOYMENTS,
    SUPPORTED_OPTIMIZATIONS, SUPPORTED_CONCURRENCIES,
)
from app.core.energy_monitor import EnergyMonitor
from app.core.system_info import get_system_info

RUST_BIN_DIR = DATA_DIR / "bin_rust"
RUST_BIN_DIR.mkdir(exist_ok=True, parents=True)

WORKLOAD_FILENAME_MAP = {
    "Matrix Multiplication": "matrix_mult",
    "Sorting": "sorting",
    "JSON Parsing": "json_parse",
    "Cryptographic Hashing": "hash_bench",
    "File Processing": "file_proc",
}

EXE = ".exe" if os.name == "nt" else ""


class ToolchainUnavailable(RuntimeError):
    """Required runtime (Go, Rust, Docker) is not installed/running."""


def validate_config(language: str, workload: str, deployment: str, optimization: str, concurrency: int):
    if workload not in SUPPORTED_WORKLOADS:
        raise ValueError(f"Unsupported workload: {workload}")
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")
    if deployment not in SUPPORTED_DEPLOYMENTS:
        raise ValueError(f"Unsupported deployment: {deployment}")
    if optimization not in SUPPORTED_OPTIMIZATIONS:
        raise ValueError(f"Unsupported optimization: {optimization}")
    if concurrency not in SUPPORTED_CONCURRENCIES:
        raise ValueError(f"Unsupported concurrency: {concurrency}")


def _run_tool(cmd: List[str], timeout: int = 180) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)


def _up_to_date(target: Path, source: Path) -> bool:
    return target.exists() and target.stat().st_mtime >= source.stat().st_mtime


def compile_rust_if_needed(source_path: Path, optimized: bool) -> Path:
    """Default = rustc defaults (opt-level 0); Optimized = -C opt-level=3."""
    target = RUST_BIN_DIR / f"{source_path.stem}{'_opt' if optimized else '_def'}{EXE}"
    if _up_to_date(target, source_path):
        return target
    cmd = ["rustc"]
    if optimized:
        cmd += ["-C", "opt-level=3"]
    cmd += [str(source_path), "-o", str(target)]
    res = _run_tool(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"Rust compilation failed: {res.stderr.strip()[:400]}")
    return target


def compile_go_if_needed(source_path: Path, optimized: bool) -> Path:
    """
    Go is compiled once (go build) so that compile time is NOT part of the measurement.
    Default = plain `go build`; Optimized = `-trimpath -ldflags "-s -w"` (smaller binary,
    the Go compiler already optimizes by default, so expect small differences).
    """
    target = GO_BIN_DIR / f"{source_path.stem}{'_opt' if optimized else '_def'}{EXE}"
    if _up_to_date(target, source_path):
        return target
    cmd = ["go", "build"]
    if optimized:
        cmd += ["-trimpath", "-ldflags", "-s -w"]
    cmd += ["-o", str(target), str(source_path)]
    res = _run_tool(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"Go build failed: {res.stderr.strip()[:400]}")
    return target


def _docker_image(language: str) -> str:
    return f"greenbench-{language.lower().replace('.', '')}"


def ensure_docker_image(language: str):
    image = _docker_image(language)
    if _run_tool(["docker", "image", "inspect", image], timeout=30).returncode == 0:
        return image
    dockerfile = DOCKERFILES_DIR / f"Dockerfile.{language.lower().replace('.', '')}"
    if not dockerfile.exists():
        raise RuntimeError(f"No Dockerfile for {language}")
    res = _run_tool(["docker", "build", "-t", image, "-f", str(dockerfile), str(BENCHMARKS_DIR)], timeout=900)
    if res.returncode != 0:
        raise RuntimeError(f"Docker build failed: {res.stderr.strip()[-400:]}")
    return image


def _native_args(language: str, file_base: str, concurrency: int, optimization: str, optimized: bool):
    conc, opt = str(concurrency), optimization
    if language == "Python":
        cmd = [sys.executable] + (["-O"] if optimized else [])
        return cmd + [str(BENCHMARKS_DIR / "python" / f"{file_base}.py"), "--concurrency", conc, "--optimization", opt]
    if language == "Node.js":
        node_bin = shutil.which("node") or "node"
        # Optimized: larger young generation (fewer scavenges) for allocation-heavy workloads
        cmd = [node_bin] + (["--max-semi-space-size=64"] if optimized else [])
        return cmd + [str(BENCHMARKS_DIR / "nodejs" / f"{file_base}.js"), "--concurrency", conc, "--optimization", opt]
    if language == "Go":
        binary = compile_go_if_needed(BENCHMARKS_DIR / "go" / f"{file_base}.go", optimized)
        return [str(binary), f"-concurrency={conc}", f"-optimization={opt}"]
    if language == "Rust":
        binary = compile_rust_if_needed(BENCHMARKS_DIR / "rust" / f"{file_base}.rs", optimized)
        return [str(binary), "--concurrency", conc, "--optimization", opt]
    raise ValueError(f"Unsupported language: {language}")


def _docker_program(language: str, file_base: str, concurrency: int, optimization: str, optimized: bool):
    """Path/args of the benchmark INSIDE the container (see app/docker/Dockerfile.*)."""
    conc, opt = str(concurrency), optimization
    if language == "Python":
        return ["python"] + (["-O"] if optimized else []) + [f"/bench/{file_base}.py", "--concurrency", conc, "--optimization", opt]
    if language == "Node.js":
        return ["node"] + (["--max-semi-space-size=64"] if optimized else []) + [f"/bench/{file_base}.js", "--concurrency", conc, "--optimization", opt]
    if language == "Go":
        return [f"/bench/bin/{file_base}_{'opt' if optimized else 'def'}", f"-concurrency={conc}", f"-optimization={opt}"]
    if language == "Rust":
        return [f"/bench/bin/{file_base}_{'opt' if optimized else 'def'}", "--concurrency", conc, "--optimization", opt]
    raise ValueError(f"Unsupported language: {language}")


# Shell wrapper executed INSIDE the container to read its own cgroup-v2 counters.
# (psutil on the host would only see the `docker` CLI process, not the workload.)
_CGROUP_WRAPPER = (
    '"$@"; rc=$?; '
    'echo "GB_MEMPEAK=$(cat /sys/fs/cgroup/memory.peak 2>/dev/null)"; '
    'echo "GB_CPUUSEC=$(awk \'/^usage_usec/{print $2}\' /sys/fs/cgroup/cpu.stat 2>/dev/null)"; '
    'exit $rc'
)


def prepare_command(language: str, workload: str, deployment: str, optimization: str, concurrency: int) -> List[str]:
    """Validates the config, checks toolchains, compiles if needed and returns the argv to run."""
    validate_config(language, workload, deployment, optimization, concurrency)
    file_base = WORKLOAD_FILENAME_MAP[workload]
    optimized = optimization == "Optimized"
    info = get_system_info()

    if deployment == "Docker":
        if not info["docker_available"]:
            raise ToolchainUnavailable("Docker is not installed or the Docker daemon is not running.")
        image = ensure_docker_image(language)
        prog = _docker_program(language, file_base, concurrency, optimization, optimized)
        return ["docker", "run", "--rm", image, "sh", "-c", _CGROUP_WRAPPER, "gb"] + prog

    if language == "Go" and not info["go_available"]:
        raise ToolchainUnavailable("Go compiler (go) is not installed on this system.")
    if language == "Rust" and not info["rust_available"]:
        raise ToolchainUnavailable("Rust compiler (rustc) is not installed on this system.")
    if language == "Node.js" and not info["node_available"]:
        raise ToolchainUnavailable("Node.js is not installed on this system.")
    return _native_args(language, file_base, concurrency, optimization, optimized)


def _peak_memory_mb(ps_proc: psutil.Process) -> float:
    """Best available peak-RSS reading for a live process (cross-platform)."""
    try:
        if sys.platform.startswith("linux"):
            with open(f"/proc/{ps_proc.pid}/status") as fh:
                for line in fh:
                    if line.startswith("VmHWM:"):
                        return int(line.split()[1]) / 1024.0
        mem = ps_proc.memory_info()
        peak = getattr(mem, "peak_wset", None)  # Windows
        return (peak or mem.rss) / (1024 * 1024)
    except Exception:
        return 0.0


def _failure(run_number: int, status: str, msg: str, exec_ms: float = 0.0) -> Dict[str, Any]:
    return {
        "run_number": run_number, "status": status, "error_message": msg[:500],
        "execution_time_ms": exec_ms, "energy_joules": None, "energy_available": False,
        "data_source": "UNAVAILABLE", "cpu_percent": 0.0, "memory_mb": 0.0, "throughput": 0.0,
    }


def execute_single_run(cmd: List[str], run_number: int, is_docker: bool = False, on_stage=None) -> Dict[str, Any]:
    """
    Runs one prepared command and measures it.
      time:    time.perf_counter() around the whole process (includes process start-up)
      CPU:     psutil CPU-time / wall-time * 100 (100% = one full core; >100% = multi-core)
      memory:  peak resident set size (psutil / VmHWM); cgroup memory.peak for Docker
      energy:  EnergyMonitor (RAPL) or UNAVAILABLE - never estimated
    """
    stage = on_stage or (lambda s: None)
    energy_mon = EnergyMonitor()

    stage("EXECUTING")
    energy_mon.start()
    t_start = time.perf_counter()
    peak_mb, cpu_seconds = 0.0, 0.0
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            ps_proc = psutil.Process(proc.pid)
        except Exception:
            ps_proc = None

        deadline = t_start + BENCH_TIMEOUT_SECONDS
        while proc.poll() is None:
            if time.perf_counter() > deadline:
                proc.kill()
                proc.communicate()
                return _failure(run_number, "FAILED", f"Timed out after {BENCH_TIMEOUT_SECONDS}s", BENCH_TIMEOUT_SECONDS * 1000.0)
            if ps_proc is not None:
                try:
                    ct = ps_proc.cpu_times()
                    cpu_seconds = max(cpu_seconds, ct.user + ct.system)
                    peak_mb = max(peak_mb, _peak_memory_mb(ps_proc))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            time.sleep(0.01)

        stdout, stderr = proc.communicate()
        t_end = time.perf_counter()
        energy = energy_mon.stop()
        stage("COLLECTING")

        wall = max(1e-6, t_end - t_start)
        execution_time_ms = round(wall * 1000.0, 2)

        if proc.returncode != 0:
            return _failure(run_number, "FAILED", stderr.strip() or stdout.strip() or f"Exit code {proc.returncode}", execution_time_ms)

        payload: Dict[str, Any] = {}
        cg_mem_peak, cg_cpu_usec = None, None
        for line in stdout.splitlines():
            line = line.strip()
            if line.startswith("GB_MEMPEAK="):
                v = line.split("=", 1)[1]
                cg_mem_peak = int(v) if v.isdigit() else None
            elif line.startswith("GB_CPUUSEC="):
                v = line.split("=", 1)[1]
                cg_cpu_usec = int(v) if v.isdigit() else None
            elif line.startswith("{") and line.endswith("}") and not payload:
                try:
                    payload = json.loads(line)
                except Exception:
                    pass
        if not payload:
            return _failure(run_number, "FAILED", "Benchmark produced no JSON result line on stdout.", execution_time_ms)

        note = None
        if is_docker:
            if cg_mem_peak is not None and cg_cpu_usec is not None:
                peak_mb = cg_mem_peak / (1024 * 1024)
                cpu_seconds = cg_cpu_usec / 1e6
            else:
                note = "Container cgroup counters unavailable; CPU/memory not measured for this Docker run."
                peak_mb, cpu_seconds = 0.0, 0.0

        operations = payload.get("operations", 0)
        bytes_proc = payload.get("bytes_processed", 0)
        # Throughput: MB/s for byte-oriented workloads, operations/s otherwise.
        throughput = round((bytes_proc / (1024 * 1024)) / wall, 2) if bytes_proc > 0 else round(operations / wall, 2)

        return {
            "run_number": run_number,
            "status": "SUCCESS",
            "error_message": note,
            "execution_time_ms": execution_time_ms,
            "energy_joules": energy["energy_joules"],
            "energy_available": energy["energy_available"],
            "data_source": energy["status"],  # "REAL MEASUREMENT" | "UNAVAILABLE" (energy channel)
            "cpu_percent": round(cpu_seconds / wall * 100.0, 2),
            "memory_mb": round(peak_mb, 2),
            "throughput": throughput,
        }
    except Exception as e:  # never crash the API
        if proc is not None and proc.poll() is None:
            proc.kill()
        return _failure(run_number, "FAILED", f"Execution error: {e}")
