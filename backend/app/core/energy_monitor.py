"""Linux powercap sampling. Package totals exclude children and alternate MMIO aliases."""

import time
from pathlib import Path


def read_int(path):
    try:
        value = int(path.read_text().strip())
        return value if value >= 0 else None
    except (OSError, ValueError):
        return None


class EnergyMonitor:
    def __init__(self, root="/sys/class/powercap"):
        self.domains = {}
        seen = set()
        paths = sorted(Path(root).glob("*:*"))
        # Some kernels expose nested zones only below their controller symlink.
        paths += [
            p
            for controller in Path(root).glob("*")
            if ":" not in controller.name
            for p in controller.glob("**/energy_uj")
            for p in [p.parent]
        ]
        for path in paths:
            try:
                name = (path / "name").read_text().strip().lower()
            except OSError:
                continue
            if "mmio" in path.name or path.resolve() in seen:
                continue
            seen.add(path.resolve())
            if name.startswith("package") or name == "dram":
                self.domains[path.name] = (
                    name,
                    path / "energy_uj",
                    read_int(path / "max_energy_range_uj"),
                )
        packages = [
            p for name, p, _ in self.domains.values() if name.startswith("package")
        ]
        self.is_supported = bool(packages) and all(
            read_int(p) is not None for p in packages
        )

    def start(self):
        self.previous = {k: read_int(path) for k, (_, path, _) in self.domains.items()}
        self.total = {k: 0 if v is not None else None for k, v in self.previous.items()}
        self.sampled = time.monotonic()

    def sample(self):
        now = time.monotonic()
        for k, (_, path, maximum) in self.domains.items():
            old, new = self.previous[k], read_int(path)
            self.previous[k] = new
            if self.total[k] is None:
                continue
            if new is None or old is None or (maximum and max(new, old) > maximum):
                self.total[k] = None
                continue
            delta = new - old
            if delta < 0:
                # Only accept a crossing near the known endpoints. Ambiguous resets invalidate the trial.
                if not maximum or old < 0.9 * maximum or new > 0.1 * maximum:
                    self.total[k] = None
                    continue
                delta += maximum
            self.total[k] += delta
        self.sampled = now

    def stop(self):
        self.sample()
        domains = {
            k: dict(name=self.domains[k][0], joules=v / 1e6 if v is not None else None)
            for k, v in self.total.items()
        }
        packages = [
            x["joules"] for x in domains.values() if x["name"].startswith("package")
        ]
        valid = bool(packages) and None not in packages
        return dict(
            energy_joules=sum(packages) if valid else None,
            energy_available=valid,
            domains=domains,
            status="REAL MEASUREMENT" if valid else "UNAVAILABLE",
            message="Package counters sampled"
            if valid
            else "Missing, unreadable or discontinuous package counter",
        )
