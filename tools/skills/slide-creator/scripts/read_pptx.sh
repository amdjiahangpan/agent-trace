#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: read_pptx.sh <presentation.pptx>" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$SCRIPT_DIR/../.venv/bin/python"

if [ -x "$VENV_PY" ]; then
  "$VENV_PY" -m markitdown "$1"
else
  python3 -m markitdown "$1"
fi
