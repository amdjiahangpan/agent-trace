#!/bin/bash
# archive-memory.sh — memory/ 日常记忆自动归档
# 用法：bash archive-memory.sh [--dry-run] [--silent]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MEMORY_DIR="${MEMORY_DIR:-$(cd "$SCRIPT_DIR/../../../../memory" && pwd)}"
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

# 归档单个文件的函数
archive_file() {
  local file="$1"
  [ -f "$file" ] || return 0
  local filename
  filename=$(basename "$file")
  local filedate="${filename%.md}"

  local file_ts
  file_ts=$(date -d "$filedate" +%s 2>/dev/null) || return 0
  local age=$(( (TODAY_TS - file_ts) / 86400 ))

  local target=""
  if [ "$age" -gt 365 ]; then
    local year="${filedate:0:4}"
    target="$MEMORY_DIR/$year"
    count_year=$((count_year+1))
  elif [ "$age" -gt 90 ]; then
    local year="${filedate:0:4}"
    local month="${filedate:5:2}"
    local quarter=$(( (10#$month - 1) / 3 + 1 ))
    target="$MEMORY_DIR/${year}-Q${quarter}"
    count_quarter=$((count_quarter+1))
  elif [ "$age" -gt 7 ]; then
    local week
    week=$(date -d "$filedate" +%G-W%V)
    target="$MEMORY_DIR/$week"
    count_week=$((count_week+1))
  else
    return 0
  fi

  # 文件已在目标目录，无需移动
  local current_dir
  current_dir=$(dirname "$file")
  if [ "$current_dir" = "$target" ]; then
    # 已在正确位置，扣除计数
    if [ "$age" -gt 365 ]; then
      count_year=$((count_year-1))
    elif [ "$age" -gt 90 ]; then
      count_quarter=$((count_quarter-1))
    else
      count_week=$((count_week-1))
    fi
    return 0
  fi

  if [ "$DRY_RUN" = true ]; then
    echo "[dry-run] ${file#$MEMORY_DIR/} → $(basename "$target")/"
  else
    mkdir -p "$target"
    case "$target" in
      "$MEMORY_DIR"/*) ;;
      *) echo "ERROR: target '$target' escapes MEMORY_DIR, aborting" >&2; exit 1 ;;
    esac
    mv "$file" "$target/"
  fi
}

# 处理根目录的 YYYY-MM-DD.md 文件
for file in "$MEMORY_DIR"/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md; do
  archive_file "$file"
done

# 处理已在 YYYY-WNN/ 子目录中的文件（可能需要进一步归档到 Q 或 year 层）
for file in "$MEMORY_DIR"/[0-9][0-9][0-9][0-9]-W[0-9][0-9]/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md; do
  archive_file "$file"
done

total=$((count_week + count_quarter + count_year))

if [ "$total" -eq 0 ]; then
  [ "$SILENT" = true ] || echo "✅ memory/ 无需归档"
else
  [ "$SILENT" = true ] || echo "📦 已归档 $total 个文件（$count_week → week, $count_quarter → quarter, $count_year → year）"
fi
