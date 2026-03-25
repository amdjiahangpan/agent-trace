#!/usr/bin/env bash
# cleanup-archive.sh — 清理 _archive/ 中超过 30 天的备份目录
#
# 用法：
#   bash tools/scripts/cleanup-archive.sh            # 清理 30 天前的备份
#   bash tools/scripts/cleanup-archive.sh --dry-run  # 预览，不实际删除
#   bash tools/scripts/cleanup-archive.sh --force-all # 清理所有备份（危险！）
#   bash tools/scripts/cleanup-archive.sh --days 7   # 自定义保留天数

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_TRACE_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
ARCHIVE_DIR="$AGENT_TRACE_DIR/_archive"
CLEANUP_LOG="$ARCHIVE_DIR/.cleanup-log"

RETAIN_DAYS=30
DRY_RUN=false
FORCE_ALL=false

# 解析参数
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)   DRY_RUN=true ;;
    --force-all) FORCE_ALL=true ;;
    --days)      RETAIN_DAYS="${2:?--days 需要跟天数}"; shift ;;
    *) echo "未知参数：$1" >&2; exit 1 ;;
  esac
  shift
done

if [[ ! -d "$ARCHIVE_DIR" ]]; then
  echo "⚠️  _archive/ 目录不存在：$ARCHIVE_DIR"
  exit 0
fi

echo "🧹 cleanup-archive.sh"
echo "   归档目录：$ARCHIVE_DIR"
if [[ "$FORCE_ALL" == true ]]; then
  echo "   模式：强制清理所有备份"
else
  echo "   保留天数：$RETAIN_DAYS 天"
fi
[[ "$DRY_RUN" == true ]] && echo "   [预览模式，不实际删除]"
echo ""

removed=0
freed=0

# 遍历 _archive/ 下的日期目录（格式 YYYY-MM-DD）
while IFS= read -r dir; do
  dir_name="$(basename "$dir")"

  # 仅处理 YYYY-MM-DD 格式的目录
  if [[ ! "$dir_name" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
    continue
  fi

  # 判断是否超期
  if [[ "$FORCE_ALL" == false ]]; then
    if [[ "$(uname)" == "Darwin" ]]; then
      dir_ts=$(date -j -f "%Y-%m-%d" "$dir_name" "+%s" 2>/dev/null || echo 0)
    else
      dir_ts=$(date -d "$dir_name" "+%s" 2>/dev/null || echo 0)
    fi
    cutoff_ts=$(date -d "$RETAIN_DAYS days ago" "+%s" 2>/dev/null || \
                date -v "-${RETAIN_DAYS}d" "+%s" 2>/dev/null || echo 0)

    if [[ "$dir_ts" -gt "$cutoff_ts" ]]; then
      continue  # 未超期，跳过
    fi
  fi

  size=$(du -sh "$dir" 2>/dev/null | cut -f1)
  echo "  → 删除 $dir_name（$size）"

  if [[ "$DRY_RUN" == false ]]; then
    rm -rf "$dir"
    echo "$(date -Iseconds) REMOVED $dir_name ($size)" >> "$CLEANUP_LOG"
  fi

  removed=$((removed + 1))
  freed=$((freed + 1))

done < <(find "$ARCHIVE_DIR" -maxdepth 1 -mindepth 1 -type d | sort)

echo ""
if [[ "$DRY_RUN" == true ]]; then
  echo "预览完成：$removed 个目录将被删除"
else
  if [[ "$removed" -eq 0 ]]; then
    echo "✅ 无需清理（所有备份均在 $RETAIN_DAYS 天内）"
  else
    echo "✅ 清理完成：已删除 $removed 个过期备份目录"
    echo "   日志记录至：$CLEANUP_LOG"
  fi
fi
