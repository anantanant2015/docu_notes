#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -x "$ROOT_DIR/venv/bin/python" ]]; then
  PYTHON_BIN="$ROOT_DIR/venv/bin/python"
else
  PYTHON_BIN="python"
fi

SUITE="${1:-tests.ui_demo}"

export RUN_SELENIUM_DEMO="${RUN_SELENIUM_DEMO:-1}"
export SELENIUM_HEADLESS="${SELENIUM_HEADLESS:-0}"
export SELENIUM_BROWSER="${SELENIUM_BROWSER:-chrome}"
export SELENIUM_DEMO_STEP_DELAY="${SELENIUM_DEMO_STEP_DELAY:-1.2}"
export SELENIUM_VERBOSE_STEPS="${SELENIUM_VERBOSE_STEPS:-1}"

echo "[demo] running suite: ${SUITE}"
echo "[demo] browser=${SELENIUM_BROWSER} headless=${SELENIUM_HEADLESS} delay=${SELENIUM_DEMO_STEP_DELAY}s"

"$PYTHON_BIN" manage.py test "$SUITE" -v 2
