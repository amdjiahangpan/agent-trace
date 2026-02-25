#!/usr/bin/env bash
set -euo pipefail

# Personal Assistant Workspace - Clean Script
# 清理临时文件和日志
# Usage: ./scripts/clean.sh [--dry-run]

DRY_RUN=false
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=true
  echo "🔍 干运行模式（不会删除文件）"
  echo ""
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

echo "🧹 Personal Assistant Workspace - 清理"
echo "工作区: $WORKSPACE_ROOT"
echo ""

cd "$WORKSPACE_ROOT"

# 清理临时文件
echo "📁 清理临时文件..."
TEMP_FILES=$(find . -type f \( -name "*.tmp" -o -name "*.log" -o -name "*.bak" -o -name "*~" -o -name ".DS_Store" -o -name "Thumbs.db" \) 2>/dev/null | grep -v everything-claude-code || true)

if [ -n "$TEMP_FILES" ]; then
  echo "$TEMP_FILES" | while read -r file; do
    if [ "$DRY_RUN" = true ]; then
      echo "  [DRY-RUN] 将删除: $file"
    else
      echo "  删除: $file"
      rm -f "$file"
    fi
  done
else
  echo "  ✓ 没有临时文件需要清理"
fi

echo ""

# 清理空目录
echo "📂 清理空目录..."
EMPTY_DIRS=$(find projects notes tasks memory -type d -empty 2>/dev/null || true)

if [ -n "$EMPTY_DIRS" ]; then
  echo "$EMPTY_DIRS" | while read -r dir; do
    if [ "$DRY_RUN" = true ]; then
      echo "  [DRY-RUN] 将删除空目录: $dir"
    else
      echo "  删除空目录: $dir"
      rmdir "$dir"
    fi
  done
else
  echo "  ✓ 没有空目录需要清理"
fi

echo ""

if [ "$DRY_RUN" = true ]; then
  echo "🔍 干运行完成（未实际删除文件）"
  echo "💡 运行 ./scripts/clean.sh 执行实际清理"
else
  echo "✅ 清理完成！"
fi

echo ""
echo "📊 当前工作区状态:"
echo "  项目数量: $(find projects -maxdepth 1 -type d 2>/dev/null | wc -l | xargs)"
echo "  笔记数量: $(find notes -type f -name "*.md" 2>/dev/null | wc -l | xargs)"
echo "  任务文件: $(find tasks -type f -name "*.md" 2>/dev/null | wc -l | xargs)"
echo "  记忆文件: $(find memory -type f -name "*.md" 2>/dev/null | wc -l | xargs)"
