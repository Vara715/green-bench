#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py=${GREENBENCH_PYTHON:-python3}
for program in "$py" node npm; do
  command -v "$program" >/dev/null || { echo "Missing $program. See README.md for operating-system prerequisites." >&2; exit 1; }
done
"$py" -c 'import sys; assert sys.version_info >= (3, 12), "Use Python 3.12 or newer"'
"$py" -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.lock
(cd frontend && npm ci)
for program in go rustc docker; do
  command -v "$program" >/dev/null || echo "Optional tool unavailable: $program"
done
echo 'Setup complete. Run scripts/doctor.sh for host capabilities.'
