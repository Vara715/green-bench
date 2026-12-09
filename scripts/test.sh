#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
(cd "$root/backend" && "$root/.venv/bin/python" -m pytest -q -rs)
(cd "$root/frontend" && npm run lint && npm run build && npm test)
