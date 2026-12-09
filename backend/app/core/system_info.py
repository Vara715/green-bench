import os
from pathlib import Path
from app.core.energy_monitor import EnergyMonitor
from app.core.config import DATA_DIR
import platform
import psutil
import shutil
import subprocess
from typing import Dict, Any


def run_cmd_quiet(cmd: list) -> str:
    try:
        res = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=5
        )
        if res.returncode == 0:
            return res.stdout.strip().split("\n")[0]
        return ""
    except Exception:
        return ""


def get_system_info() -> Dict[str, Any]:
    # CPU
    cpu_model = platform.processor() or "Unknown CPU"
    try:
        if platform.system() == "Linux" and os.path.exists("/proc/cpuinfo"):
            with open("/proc/cpuinfo") as fh:
                for line in fh:
                    if line.lower().startswith(("model name", "hardware")):
                        cpu_model = line.split(":", 1)[1].strip()
                        break
        if platform.system() == "Windows":
            # On Windows, platform.processor() often gives something like Intel64 Family 6 Model...
            # Query wmic or registry or environment if available
            wmic_res = run_cmd_quiet(["wmic", "cpu", "get", "name"])
            lines = [
                line.strip()
                for line in wmic_res.split("\n")
                if line.strip() and "Name" not in line
            ]
            if lines:
                cpu_model = lines[0]
    except Exception:
        pass

    # RAM
    mem = psutil.virtual_memory()
    total_ram_gb = round(mem.total / (1024**3), 2)
    available_ram_gb = round(mem.available / (1024**3), 2)

    # Runtimes
    python_ver = platform.python_version()
    node_ver = run_cmd_quiet(["node", "--version"])
    go_ver = run_cmd_quiet(["go", "version"])
    rust_ver = run_cmd_quiet(["rustc", "--version"])
    # `docker version` (server) only succeeds when the daemon is reachable
    docker_server = run_cmd_quiet(
        ["docker", "version", "--format", "{{.Server.Version}}"]
    )
    docker_ver = f"Docker {docker_server}" if docker_server else ""

    # RAPL Support
    rapl_available = EnergyMonitor().is_supported

    def sysfs(name):
        try:
            return Path(name).read_text().strip()
        except OSError:
            return None

    return {
        "architecture": platform.machine(),
        "kernel": platform.release(),
        "governor": sysfs("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
        "frequency_khz": sysfs("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq"),
        "intel_no_turbo": sysfs("/sys/devices/system/cpu/intel_pstate/no_turbo"),
        "boost": sysfs("/sys/devices/system/cpu/cpufreq/boost"),
        "temperature_c": temperature(),
        "background_cpu_percent": psutil.cpu_percent(interval=0.1),
        "power_source": {
            p.parent.name: sysfs(p)
            for p in Path("/sys/class/power_supply").glob("*/online")
        },
        "disk_free_mb": shutil.disk_usage(DATA_DIR).free // 2**20,
        "filesystem": run_cmd_quiet(
            ["findmnt", "-n", "-o", "FSTYPE", "-T", str(DATA_DIR)]
        ),
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "cpu_model": cpu_model,
        "cpu_cores_physical": psutil.cpu_count(logical=False) or 1,
        "cpu_cores_logical": psutil.cpu_count(logical=True) or 1,
        "total_ram_gb": total_ram_gb,
        "available_ram_gb": available_ram_gb,
        "python_version": python_ver or "Unavailable",
        "python_available": bool(python_ver),
        "node_version": node_ver or "Unavailable",
        "node_available": bool(node_ver),
        "go_version": go_ver or "Unavailable",
        "go_available": bool(go_ver),
        "rust_version": rust_ver or "Unavailable",
        "rust_available": bool(rust_ver),
        "docker_version": docker_ver or "Unavailable",
        "docker_available": bool(docker_ver),
        "rapl_available": rapl_available,
        "energy_meter_status": "REAL MEASUREMENT" if rapl_available else "UNAVAILABLE",
        "energy_status_message": (
            "Intel RAPL hardware energy counters detected."
            if rapl_available
            else "Hardware energy measurement unavailable on this system."
        ),
    }


def temperature():
    try:
        readings = psutil.sensors_temperatures()
        temps = [
            t.current
            for chip, group in readings.items()
            if chip in ("coretemp", "k10temp", "cpu_thermal")
            for t in group
            if t.current is not None
        ]
        return max(temps, default=None)
    except (OSError, AttributeError):
        return None
