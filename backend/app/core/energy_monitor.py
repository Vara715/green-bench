import os
import glob
from typing import Dict, Any, List


class EnergyMonitor:
    """
    Hardware energy monitor abstraction.

    On Linux hosts exposing Intel RAPL (/sys/class/powercap/intel-rapl) the cumulative
    package energy counters (microjoules) are sampled before and after a benchmark.
    If RAPL is unavailable or unreadable, NO value is invented: the monitor reports
    UNAVAILABLE and energy_joules = None.

    Caveat (documented in README): RAPL package energy is system/socket-wide, so it
    includes background activity of other processes, not only the benchmark.
    """

    RAPL_BASE = "/sys/class/powercap/intel-rapl"

    def __init__(self):
        self.rapl_files: List[str] = self._detect_rapl_files()
        self.is_supported = len(self.rapl_files) > 0
        self.start_energy_uj: Dict[str, int] = {}
        self.max_range_uj: Dict[str, int] = {f: self._read_max_range(f) for f in self.rapl_files}

    def _detect_rapl_files(self) -> List[str]:
        if not os.path.exists(self.RAPL_BASE):
            return []
        # Top-level package domains only (intel-rapl:N), so sub-domains are not double counted.
        files = glob.glob(f"{self.RAPL_BASE}/intel-rapl:[0-9]*/energy_uj")
        files = [f for f in files if f.count("intel-rapl:") == 1]
        return sorted(f for f in files if os.access(f, os.R_OK) and self._read_file_safe(f) is not None)

    @staticmethod
    def _read_file_safe(path: str):
        try:
            with open(path, "r") as fh:
                return int(fh.read().strip())
        except Exception:
            return None

    def _read_max_range(self, energy_file: str) -> int:
        val = self._read_file_safe(os.path.join(os.path.dirname(energy_file), "max_energy_range_uj"))
        return val or 0

    def start(self):
        if self.is_supported:
            self.start_energy_uj = {f: (self._read_file_safe(f) or 0) for f in self.rapl_files}

    def stop(self) -> Dict[str, Any]:
        if not self.is_supported:
            return {
                "energy_joules": None,
                "energy_available": False,
                "status": "UNAVAILABLE",
                "message": "Hardware energy measurement unavailable on this system.",
            }

        total_uj = 0
        for f in self.rapl_files:
            start_val = self.start_energy_uj.get(f, 0)
            end_val = self._read_file_safe(f)
            if end_val is None:
                return {
                    "energy_joules": None,
                    "energy_available": False,
                    "status": "UNAVAILABLE",
                    "message": "Hardware energy measurement unavailable on this system.",
                }
            if end_val >= start_val:
                total_uj += end_val - start_val
            else:  # counter wrapped around max_energy_range_uj
                total_uj += (self.max_range_uj.get(f, 0) - start_val) + end_val

        energy_j = round(total_uj / 1_000_000.0, 4)
        return {
            "energy_joules": energy_j,
            "energy_available": True,
            "status": "REAL MEASUREMENT",
            "message": f"Intel RAPL package energy: {energy_j} J",
        }
