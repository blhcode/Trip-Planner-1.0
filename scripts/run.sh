#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  echo "Creating virtual environment in .venv ..."
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "Installing dependencies ..."
pip install -q -r requirements.txt

if [[ ! -f .env ]] && [[ -f .env.example ]]; then
  cp .env.example .env
fi

export PYTHONPATH="${ROOT}"

pick_port() {
  local start="${1:-8765}"
  local port="$start"
  while [[ "$port" -lt $((start + 50)) ]]; do
    if ! ss -ltn 2>/dev/null | awk '{print $4}' | grep -q ":${port}$"; then
      if ! lsof -i ":${port}" -sTCP:LISTEN >/dev/null 2>&1; then
        echo "$port"
        return 0
      fi
    fi
    port=$((port + 1))
  done
  echo "$start"
}

PORT="${PORT:-$(pick_port 8765)}"
HOST="${HOST:-0.0.0.0}"

LAN_IP="$(hostname -I 2>/dev/null | awk '{print $1}')"
LAN_IP="${LAN_IP:-your-local-ip}"

echo ""
echo "  Trip Planner — share on your network:"
echo "    http://${LAN_IP}:${PORT}"
echo "  On this machine:"
echo "    http://127.0.0.1:${PORT}"
echo "  Press Ctrl+C to stop."
echo ""

exec python -m uvicorn src.api.main:app --host "$HOST" --port "$PORT" --reload
