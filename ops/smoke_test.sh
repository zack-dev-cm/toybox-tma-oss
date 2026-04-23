#!/usr/bin/env bash
set -euo pipefail

BASE="${1:-${TOYBOX_BASE_URL:-}}"
if [ -z "$BASE" ]; then
  printf 'Usage: %s <base-url>\n' "$0" >&2
  exit 2
fi

echo "[1/3] healthz"
curl -fsS "$BASE/healthz" >/dev/null
echo "ok"

echo "[2/3] api/config"
curl -fsS "$BASE/api/config" >/dev/null
echo "ok"

echo "[3/3] index.html"
curl -fsSI "$BASE/" | head -n 5
echo "ok"
