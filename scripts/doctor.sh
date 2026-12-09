#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root/backend"
exec "$root/.venv/bin/python" -m app.cli doctor
