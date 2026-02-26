#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -z "${DB_HOST_PORT:-}" ]] && ss -ltn | grep -q ':5432 '; then
  export DB_HOST_PORT=55432
  echo "[demo] host port 5432 is busy; using DB_HOST_PORT=${DB_HOST_PORT}"
fi

echo "[demo] starting docker stack (db + tiny-llm + web)..."
docker compose up --build -d db tiny-llm web

echo "[demo] waiting for web container to be ready..."
for i in {1..40}; do
  if curl -fsS http://localhost:8000/ >/dev/null 2>&1; then
    echo "[demo] web is ready"
    break
  fi
  sleep 3
  if [ "$i" -eq 40 ]; then
    echo "[demo] web did not become ready in time"
    exit 1
  fi
done

echo "[demo] ensuring deterministic demo data..."
docker compose exec -T web python3 manage.py seed_demo_data --reset

echo "[demo] run Selenium playback from host (requires browser driver):"
echo "RUN_SELENIUM_DEMO=1 python manage.py test tests.ui_automation -v 2"
