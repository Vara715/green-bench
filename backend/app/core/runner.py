"""Trusted native and Docker preparation, Linux process-group accounting and validation."""

import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uuid import uuid4

import psutil
from app.core.config import BENCHMARKS_DIR, DATA_DIR, DOCKERFILES_DIR
from app.core.energy_monitor import EnergyMonitor
from app.research.lease import inherited_fds
from app.research.design import PROFILES_BY_LANGUAGE, WORKERS
from app.research.workloads import PORTS, verify

TOOLS = {
    "Python": (sys.executable, "python", "py"),
    "Node.js": ("node", "nodejs", "js"),
    "Go": ("go", "go", "go"),
    "Rust": ("rustc", "rust", "rs"),
}


class ToolchainUnavailable(RuntimeError):
    pass


def tool(argv, timeout=300, env=None):
    try:
        p = subprocess.run(
            argv, capture_output=True, text=True, timeout=timeout, env=env
        )
    except FileNotFoundError as exc:
        raise ToolchainUnavailable(f"{argv[0]} is unavailable") from exc
    if p.returncode:
        raise RuntimeError(p.stderr[-1000:] or f"{argv[0]} exited {p.returncode}")
    return p.stdout.strip()


def validate_config(language, workload, deployment, optimization, concurrency):
    if (
        language not in TOOLS
        or workload not in PORTS
        or deployment not in ("Docker", "Native")
        or concurrency not in WORKERS
    ):
        raise ValueError("Unsupported benchmark configuration")
    if optimization not in PROFILES_BY_LANGUAGE[language]:
        raise ValueError(f"{language} {optimization} is inapplicable")


def prepare(config):
    language, workload, deploy, opt, w = (
        config[k]
        for k in ("language", "workload", "deployment", "optimization", "concurrency")
    )
    validate_config(language, workload, deploy, opt, w)
    exe, folder, ext = TOOLS[language]
    flags, rationale = PROFILES_BY_LANGUAGE[language][opt]
    stem = PORTS[workload]
    src = BENCHMARKS_DIR / folder
    source = src / f"{stem}.{ext}"
    h = hashlib.sha256()
    for f in sorted(src.glob(f"*.{ext}")):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    h.update(json.dumps([flags, platform.machine(), platform.system()]).encode())
    if deploy == "Docker":
        if not shutil.which("docker"):
            raise ToolchainUnavailable("Docker CLI unavailable")
        try:
            tool(["docker", "info", "--format", "{{.ServerVersion}}"], 15)
        except RuntimeError as exc:
            raise ToolchainUnavailable("Docker daemon unavailable") from exc
        recipe = DOCKERFILES_DIR / f"Dockerfile.{folder}"
        h.update(recipe.read_bytes())
        tag = f"greenbench-{folder}:{h.hexdigest()[:24]}"
        try:
            image = tool(["docker", "image", "inspect", "-f", "{{.Id}}", tag])
        except RuntimeError:
            tool(
                [
                    "docker",
                    "build",
                    "--build-arg",
                    f"LEVEL={opt}",
                    "-f",
                    str(recipe),
                    "-t",
                    tag,
                    str(BENCHMARKS_DIR),
                ],
                900,
            )
            image = tool(["docker", "image", "inspect", "-f", "{{.Id}}", tag])
        runtime = "python" if language == "Python" else exe
        version = tool(
            [
                "docker",
                "run",
                "--rm",
                "--network=none",
                image,
                runtime,
                "version" if language == "Go" else "--version",
            ]
        )
        cmd = (
            [runtime, *flags, f"/bench/{stem}.{ext}"]
            if language in ("Python", "Node.js")
            else [f"/bench/bin/{stem}"]
        )
    else:
        image = None
        version = tool([exe, "version" if language == "Go" else "--version"])
        h.update(version.encode())
        if language in ("Python", "Node.js"):
            if language == "Node.js" and flags:
                tool([exe, *flags, "-e", "void 0"])
            cmd = [exe, *flags, str(source)]
        else:
            cache = DATA_DIR / "build" / h.hexdigest()
            cache.mkdir(parents=True, exist_ok=True)
            target = cache / stem
            if not target.exists():
                with tempfile.TemporaryDirectory(dir=cache) as tmp:
                    binary = str(Path(tmp) / stem)
                    env = dict(
                        os.environ,
                        GOCACHE=str(DATA_DIR / "gocache"),
                        GOENV="off",
                        GOFLAGS="",
                        CGO_ENABLED="0",
                        GOTOOLCHAIN="local",
                    )
                    argv = (
                        [
                            exe,
                            "build",
                            *flags,
                            "-o",
                            binary,
                            str(source),
                            str(src / "suite.go"),
                        ]
                        if language == "Go"
                        else [exe, *flags, str(source), "-o", binary]
                    )
                    tool(argv, env=env)
                    os.replace(binary, target)
            cmd = [str(target)]
    return dict(
        command=cmd,
        runtime_version=version,
        image_digest=image,
        flags=flags,
        rationale=rationale,
        build_key=h.hexdigest(),
    )


def derived(duration, units, raw, idle):
    idle_j = duration * idle if idle is not None else None
    adjusted = raw - idle_j if raw is not None and idle_j is not None else None
    return dict(
        duration_seconds=duration,
        execution_time_ms=duration * 1000,
        raw_energy_joules=raw,
        idle_power_watts=idle,
        idle_energy_joules=idle_j,
        adjusted_energy_joules=adjusted,
        average_power_watts=raw / duration
        if raw is not None and duration > 0
        else None,
        throughput=units / duration if units is not None and duration > 0 else None,
        energy_efficiency=units / adjusted
        if units is not None and adjusted is not None and adjusted > 0
        else None,
        energy_per_work_unit=adjusted / units
        if adjusted is not None and adjusted > 0 and units
        else None,
    )


CGROUP = '"$@"; rc=$?; echo "GB_CPU=$(awk \'/^usage_usec/{print $2}\' /sys/fs/cgroup/cpu.stat)"; echo "GB_RSS=$(cat /sys/fs/cgroup/memory.peak)"; exit $rc'


def execute(
    prepared,
    config,
    expected,
    directory,
    timeout=120,
    idle=None,
    affinity=(),
    cancel=lambda: False,
):
    with tempfile.TemporaryDirectory(dir=directory) as trial_dir:
        os.link(Path(directory) / "input.bin", Path(trial_dir) / "input.bin")
        return measured_process(
            prepared, config, expected, trial_dir, timeout, idle, affinity, cancel
        )


class BenchmarkFailure(RuntimeError):
    def __init__(self, message, metrics, cancelled=False):
        super().__init__(message)
        self.metrics = metrics
        self.cancelled = cancelled


def measured_process(
    prepared, config, expected, directory, timeout, idle, affinity, cancel
):
    cmd = prepared["command"] + [
        str(config["concurrency"]),
        str(expected["input_size"]),
        str(config["seed"]),
    ]
    image = prepared["image_digest"]
    name = "gb-" + uuid4().hex
    if image:
        cmd = [
            "docker",
            "run",
            "--name",
            name,
            "--rm",
            "--network=none",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=256",
            "--user",
            "65534:65534",
            "--workdir",
            "/tmp",
            "--mount",
            f"type=bind,src={Path(directory).resolve() / 'input.bin'},dst=/tmp/input.bin,readonly",
            *(["--cpuset-cpus", ",".join(map(str, affinity))] if affinity else []),
            image,
            "sh",
            "-c",
            CGROUP,
            "gb",
            *cmd,
        ]
    elif affinity:
        cmd = ["taskset", "-c", ",".join(map(str, affinity)), *cmd]
    meter = EnergyMonitor()
    peak = None
    failure = None
    cancelled = False
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        meter.start()
        start = time.perf_counter()
        proc = subprocess.Popen(
            cmd,
            cwd=directory,
            stdout=stdout,
            stderr=stderr,
            start_new_session=True,
            pass_fds=inherited_fds(),
        )
        try:
            root = psutil.Process(proc.pid)
            next_cancel = start + 0.25
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    break
                now = time.perf_counter()
                if now - start > timeout:
                    failure = "Benchmark exceeded timeout"
                    break
                if now >= next_cancel:
                    if cancel():
                        failure = "Trial cancelled"
                        cancelled = True
                        break
                    next_cancel = now + 0.25
                if now - meter.sampled >= 0.1:
                    meter.sample()
                if not image:
                    try:
                        rss = sum(
                            p.memory_info().rss
                            for p in [root, *root.children(recursive=True)]
                            if p.is_running()
                        )
                        peak = max(peak or 0, rss)
                    except psutil.Error:
                        pass
                time.sleep(0.002)
        finally:
            if proc.returncode is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                _, status, usage = os.wait4(proc.pid, 0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                if image:
                    subprocess.run(
                        ["docker", "rm", "-f", name], capture_output=True, timeout=30
                    )
            duration = time.perf_counter() - start
            reading = meter.stop()
        stdout.seek(0)
        stderr.seek(0)
        lines = stdout.read(65536).decode().splitlines()
        errors = stderr.read(4096).decode(errors="replace")
    out = {}
    try:
        decoded = json.loads(lines[0]) if lines else {}
        if isinstance(decoded, dict):
            out = decoded
        if proc.returncode:
            raise ValueError(f"Exit {proc.returncode}: {errors[-1000:]}")
        verify(out, expected, config["concurrency"])
    except (ValueError, TypeError) as exc:
        failure = failure or str(exc)
    if image:
        stats = dict(s.split("=", 1) for s in lines[1:] if "=" in s)
        cpu = int(stats["GB_CPU"]) / 1e6 if stats.get("GB_CPU", "").isdigit() else None
        peak = int(stats["GB_RSS"]) if stats.get("GB_RSS", "").isdigit() else None
    else:
        cpu = usage.ru_utime + usage.ru_stime
        peak = max(peak or 0, usage.ru_maxrss * 1024) or None
    metrics = derived(
        duration,
        expected["completed_work_units"] if not failure else None,
        reading["energy_joules"],
        idle,
    )
    quality = []
    if not reading["energy_available"]:
        quality.append(reading["message"])
    if (
        metrics["adjusted_energy_joules"] is not None
        and metrics["adjusted_energy_joules"] <= 0
    ):
        quality.append("Nonpositive adjusted energy")
    result = dict(
        **metrics,
        output=out,
        checksum_valid=not bool(failure),
        return_code=proc.returncode,
        cpu_seconds=cpu,
        cpu_percent=cpu * 100 / duration if cpu is not None else None,
        memory_mb=peak / 2**20 if peak is not None else None,
        energy_domains=reading["domains"],
        quality=quality,
        throughput_unit=expected["work_unit_type"] + "/s",
        data_source="REAL",
        measurement_source=reading["status"],
    )
    if failure:
        raise BenchmarkFailure(failure, result, cancelled)
    return result
