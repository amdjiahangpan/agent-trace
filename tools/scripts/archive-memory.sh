#!/bin/bash
# archive-memory.sh — memory/ 日常记忆自动归档
# 用法：bash archive-memory.sh [--dry-run] [--silent]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MEMORY_DIR="${MEMORY_DIR:-$(cd "$SCRIPT_DIR/../../memory" && pwd)}"
[[ -d "$MEMORY_DIR" ]] || { echo "ERROR: MEMORY_DIR '$MEMORY_DIR' does not exist" >&2; exit 1; }

DRY_RUN=false
SILENT=false
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=true ;;
    --silent)  SILENT=true  ;;
  esac
done

TODAY_TS=$(date +%s)
count_week=0; count_quarter=0; count_year=0

for file in "$MEMORY_DIR"/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md; do
  [ -f "$file" ] || continue
  filename=$(basename "$file")
  filedate="${filename%.md}"

  file_ts=$(date -d "$filedate" +%s 2>/dev/null) || continue
  age=$(( (TODAY_TS - file_ts) / 86400 ))

  if [ "$age" -gt 365 ]; then
    year="${filedate:0:4}"
    target="$MEMORY_DIR/$year"
    ((count_year++)) || true
  elif [ "$age" -gt 90 ]; then
    year="${filedate:0:4}"
    month="${filedate:5:2}"
    quarter=$(( (10#$month - 1) / 3 + 1 ))
    target="$MEMORY_DIR/${year}-Q${quarter}"
    ((count_quarter++)) || true
  elif [ "$age" -gt 7 ]; then
    week=$(date -d "$filedate" +%G-W%V)
    target="$MEMORY_DIR/$week"
    ((count_week++)) || true
  else
    continue
  fi

  if [ "$DRY_RUN" = true ]; then
    echo "[dry-run] $filename → $(basename "$target")/"
  else
    mkdir -p "$target"
    case "$target" in
      "$MEMORY_DIR"/*) ;;
      *) echo "ERROR: target '$target' escapes MEMORY_DIR, aborting" >&2; exit 1 ;;
    esac
    mv "$file" "$target/"
  fi
done

total=$((count_week + count_quarter + count_year))

if [ "$total" -eq 0 ]; then
  [ "$SILENT" = true ] || echo "✅ memory/ 无需归档"
else
  [ "$SILENT" = true ] || echo "📦 已归档 $total 个文件（$count_week → week, $count_quarter → quarter, $count_year → year）"
fi
