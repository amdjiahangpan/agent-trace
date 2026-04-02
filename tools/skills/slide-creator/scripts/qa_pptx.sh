#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: qa_pptx.sh <presentation.pptx> [output-dir]" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$SCRIPT_DIR/../.venv/bin/python"
PPTX="$1"
OUTDIR="${2:-$(dirname "$PPTX")/qa}"
BASENAME="$(basename "$PPTX" .pptx)"
PDF="$OUTDIR/$BASENAME.pdf"
IMG_PREFIX="$OUTDIR/$BASENAME"

mkdir -p "$OUTDIR"

echo "[1/3] Extracting text"
if [ -x "$VENV_PY" ]; then
  "$VENV_PY" -m markitdown "$PPTX" > "$OUTDIR/$BASENAME.txt"
else
  python3 -m markitdown "$PPTX" > "$OUTDIR/$BASENAME.txt"
fi

echo "[2/3] Converting PPTX to PDF"
soffice --headless --convert-to pdf --outdir "$OUTDIR" "$PPTX" >/dev/null

echo "[3/3] Rendering slide images"
pdftoppm -jpeg -r 150 "$PDF" "$IMG_PREFIX" >/dev/null

echo "QA artifacts written to: $OUTDIR"
