"""Source-level provenance independent of Git tracking and compiler timestamps."""

import hashlib
from app.core.config import BASE_DIR, DATA_DIR


def software_digest():
    h = hashlib.sha256()
    for root, dirs, files in BASE_DIR.walk():
        dirs[:] = sorted(
            d
            for d in dirs
            if d not in ("data", "__pycache__") and (root / d).resolve() != DATA_DIR
        )
        for name in sorted(files):
            f = root / name
            if f.suffix in (".py", ".go", ".rs", ".js") or name.startswith(
                "Dockerfile"
            ):
                h.update(str(f.relative_to(BASE_DIR)).encode() + b"\0" + f.read_bytes())
    return h.hexdigest()
