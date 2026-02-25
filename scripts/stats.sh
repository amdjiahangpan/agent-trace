#!/usr/bin/env bash
set -euo pipefail

# Personal Assistant Workspace - Statistics Script
# 显示工作区统计信息
# Usage: ./scripts/stats.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$WORKSPACE_ROOT"

echo "📊 Personal Assistant Workspace - 统计信息"
echo "工作区: $WORKSPACE_ROOT"
echo ""

# 项目统计
echo "📦 项目管理"
if [ -d "projects" ]; then
  PROJECT_COUNT=$(find projects -maxdepth 1 -mindepth 1 -type d 2>/dev/null | wc -l | xargs)
  echo "  项目数量: $PROJECT_COUNT"

  if [ "$PROJECT_COUNT" -gt 0 ]; then
    echo "  项目列表:"
    find projects -maxdepth 1 -mindepth 1 -type d -exec basename {} \; | sort | sed 's/^/    - /'
  fi
else
  echo "  ⚠️  projects/ 目录不存在"
fi

echo ""

# 笔记统计
echo "📝 笔记管理"
if [ -d "notes" ]; then
  DAILY_COUNT=$(find notes/daily -type f -name "*.md" 2>/dev/null | wc -l | xargs)
  LEARNING_COUNT=$(find notes/learning -type f -name "*.md" 2>/dev/null | wc -l | xargs)
  MEETINGS_COUNT=$(find notes/meetings -type f -name "*.md" 2>/dev/null | wc -l | xargs)
  IDEAS_COUNT=$(find notes/ideas -type f -name "*.md" 2>/dev/null | wc -l | xargs)

  echo "  每日笔记: $DAILY_COUNT 篇"
  echo "  学习笔记: $LEARNING_COUNT 篇"
  echo "  会议记录: $MEETINGS_COUNT 篇"
  echo "  想法收集: $IDEAS_COUNT 篇"

  # 最近的笔记
  RECENT_NOTES=$(find notes -type f -name "*.md" -mtime -7 2>/dev/null | wc -l | xargs)
  echo "  近 7 天更新: $RECENT_NOTES 篇"
else
  echo "  ⚠️  notes/ 目录不存在"
fi

echo ""

# 任务统计
echo "✅ 任务管理"
if [ -d "tasks" ]; then
  if [ -f "tasks/todo.md" ]; then
    TODO_COUNT=$(grep -c "^- \[ \]" tasks/todo.md 2>/dev/null || echo "0")
    echo "  待办任务: $TODO_COUNT 个"
  fi

  if [ -f "tasks/in-progress.md" ]; then
    IN_PROGRESS_COUNT=$(grep -c "^- \[ \]" tasks/in-progress.md 2>/dev/null || echo "0")
    echo "  进行中: $IN_PROGRESS_COUNT 个"
  fi

  if [ -f "tasks/done.md" ]; then
    DONE_COUNT=$(grep -c "^- \[x\]" tasks/done.md 2>/dev/null || echo "0")
    echo "  已完成: $DONE_COUNT 个"
  fi
else
  echo "  ⚠️  tasks/ 目录不存在"
fi

echo ""

# 会话记忆统计
echo "🧠 会话记忆"
if [ -d "memory" ]; then
  MEMORY_COUNT=$(find memory -type f -name "*.md" 2>/dev/null | wc -l | xargs)
  echo "  记忆文件: $MEMORY_COUNT 个"

  if [ "$MEMORY_COUNT" -gt 0 ]; then
    LATEST_MEMORY=$(find memory -type f -name "*.md" -exec basename {} \; | sort -r | head -1)
    echo "  最新记忆: $LATEST_MEMORY"
  fi
else
  echo "  ⚠️  memory/ 目录不存在"
fi

echo ""

# 存储统计
echo "💾 存储空间"
if command -v du &> /dev/null; then
  TOTAL_SIZE=$(du -sh . 2>/dev/null | cut -f1)
  PROJECTS_SIZE=$(du -sh projects 2>/dev/null | cut -f1 || echo "N/A")
  NOTES_SIZE=$(du -sh notes 2>/dev/null | cut -f1 || echo "N/A")
  MEMORY_SIZE=$(du -sh memory 2>/dev/null | cut -f1 || echo "N/A")

  echo "  总大小: $TOTAL_SIZE"
  echo "  projects/: $PROJECTS_SIZE"
  echo "  notes/: $NOTES_SIZE"
  echo "  memory/: $MEMORY_SIZE"
fi

echo ""

# 最近活动
echo "⏱️  最近活动"
RECENT_FILES=$(find projects notes tasks memory -type f -name "*.md" -mtime -1 2>/dev/null | head -5)
if [ -n "$RECENT_FILES" ]; then
  echo "  最近 24 小时修改的文件:"
  echo "$RECENT_FILES" | while read -r file; do
    echo "    - $file"
  done
else
  echo "  最近 24 小时无文件更新"
fi

echo ""
echo "📅 统计生成时间: $(date '+%Y-%m-%d %H:%M:%S')"
