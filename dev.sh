#!/usr/bin/env bash
# Start Segue: backend on :8888 and frontend on :5173. Stop both with Ctrl+C.
set -e
cd "$(dirname "$0")"

# pick the newest Python 3 available (3.10 or newer needed)
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
    PY="$c"; break
  fi
done
[ -z "$PY" ] && { echo "Need Python 3.10 or newer. Try: brew install python@3.12"; exit 1; }

# the old spike venv ran Python 3.9, so rebuild it if it is too old
if [ -d .venv ] && ! .venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
  echo "Rebuilding .venv with $PY"; rm -rf .venv
fi
[ -d .venv ] || "$PY" -m venv .venv
.venv/bin/pip install -q -r backend/requirements.txt

[ -d frontend/node_modules ] || (cd frontend && npm install --no-audit --no-fund)

if ! grep -Eq '^SPOTIPY_CLIENT_ID=.+' .env 2>/dev/null; then
  echo "Heads up: SPOTIPY_CLIENT_ID is empty in .env, so Spotify sign in will not work yet."
fi

trap 'kill 0' EXIT
(cd backend && ../.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8888) &
(cd frontend && npm run dev) &
echo "Open http://127.0.0.1:5173"
wait
