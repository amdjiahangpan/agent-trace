#!/bin/bash
# archive-memory.sh — 把 memory/ 里的每日日志放到 YYYY/YYYY-QN/YYYY-WNN/ 下
# 位置只由日期决定（见 config.sh 的 memory_path），已在正确位置的不动。
# 用法：bash archive-memory.sh [--dry-run]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="${WORKSPACE_ROOT:-$(cd "$SCRIPT_DIR/../../../../.." && pwd)}"
source "$SCRIPT_DIR/../../../scripts/lib/config.sh"
MEMORY_DIR="${MEMORY_DIR:-$(cd "$SCRIPT_DIR/../../../../memory" && pwd)}"
[[ -d "$MEMORY_DIR" ]] || { echo "ERROR: MEMORY_DIR '$MEMORY_DIR' does not exist" >&2; exit 1; }

DRY_RUN=false
[ "${1:-}" = "--dry-run" ] && DRY_RUN=true

moved=0
while IFS= read -r -d '' file; do
  target=$(memory_path "$MEMORY_DIR" "$(basename "$file" .md)") || continue  # 文件名不是有效日期
  [ "$file" = "$target" ] && continue
  moved=$((moved+1))
  if [ "$DRY_RUN" = true ]; then
    echo "[dry-run] ${file#"$MEMORY_DIR"/} → ${target#"$MEMORY_DIR"/}"
    continue
  fi
  mkdir -p "$(dirname "$target")"
  if [ -e "$target" ]; then  # 同一天两处都写过：接到后面，不覆盖
    { echo; cat "$file"; } >> "$target"
    rm "$file"
  else
    mv "$file" "$target"
  fi
done < <(find "$MEMORY_DIR" -type f -name '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md' -print0)

if [ "$moved" -eq 0 ]; then
  echo "无需归档"
elif [ "$DRY_RUN" = true ]; then
  echo "将归档 $moved 个文件"
else
  echo "已归档 $moved 个文件"
fi
