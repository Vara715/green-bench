#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
if (( EUID == 0 )); then echo 'Launch GreenBench from an unprivileged account.' >&2; exit 1; fi
if [[ ! -x "$root/.venv/bin/python" || ! -x "$root/frontend/node_modules/.bin/vite" ]]; then
  echo "Install project dependencies using ./scripts/setup.sh" >&2; exit 1
fi
(cd "$root/backend" && exec "$root/.venv/bin/python" -m uvicorn app.main:app --host 127.0.0.1 --port 8000) &
api_pid=$!
(cd "$root/frontend" && exec ./node_modules/.bin/vite --host 127.0.0.1 --port 5173 --strictPort) &
ui_pid=$!
cleanup(){ kill "$api_pid" "$ui_pid" 2>/dev/null || true; wait "$api_pid" "$ui_pid" 2>/dev/null || true; }
trap cleanup EXIT
trap 'exit 130' INT TERM
wait -n "$api_pid" "$ui_pid"
