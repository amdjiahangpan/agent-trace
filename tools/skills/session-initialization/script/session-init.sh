#!/bin/bash
# session-init.sh — agent-trace session 初始化主入口
# 串联: archive-memory → sync-skills → env-signal-scan → task-check
# 输出: /tmp/agent-trace-report.md
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="${WORKSPACE_ROOT:-$(cd "$SCRIPT_DIR/../../../../.." && pwd)}"
source "$SCRIPT_DIR/../../../scripts/lib/config.sh"
# 支持测试覆盖
REPORT="${REPORT_OVERRIDE:-/tmp/agent-trace-report.md}"
TODAY_DAY="${TODAY_DAY_OVERRIDE:-$(date +%d)}"
TODAY=$(date +%Y-%m-%d)
YESTERDAY=$(date -d "yesterday" +%Y-%m-%d)
MEMORY_DIR="$(cd "$SCRIPT_DIR/../../../../memory" && pwd)"

> "$REPORT"

# ── 记忆状态 ──────────────────────────────────────────────
echo "## 🧠 记忆状态" >> "$REPORT"

today_file=$(find_memory_file "$MEMORY_DIR" "$TODAY")
if [ -n "$today_file" ]; then
  echo "- 今日记忆：$TODAY.md（已存在，路径: ${today_file#$MEMORY_DIR/}）" >> "$REPORT"
else
  echo "- 今日记忆：$TODAY.md（不存在，待创建）" >> "$REPORT"
fi

yesterday_file=$(find_memory_file "$MEMORY_DIR" "$YESTERDAY")
if [ -n "$yesterday_file" ]; then
  echo "- 昨日记忆：$YESTERDAY.md（可读，路径: ${yesterday_file#$MEMORY_DIR/}）" >> "$REPORT"
else
  echo "- 昨日记忆：$YESTERDAY.md（不存在）" >> "$REPORT"
fi

archive_out=$(bash "$SCRIPT_DIR/archive-memory.sh" --silent 2>/dev/null || echo "")
if [ -n "$archive_out" ]; then
  echo "- 归档：$archive_out" >> "$REPORT"
else
  echo "- 归档：无需归档" >> "$REPORT"
fi

echo "" >> "$REPORT"

# ── 环境状态 ──────────────────────────────────────────────
echo "## 🔧 环境状态" >> "$REPORT"

sync_out=$(bash "$SCRIPT_DIR/../../../scripts/sync-skills.sh" 2>/dev/null || echo "⚠️ sync-skills 失败")
echo "- Skills 同步：$sync_out" >> "$REPORT"

garden_out=$(bash "$SCRIPT_DIR/../../../scripts/garden.sh" 2>/dev/null || echo "⚠️ garden 扫描失败")
echo "- Harness garden：$garden_out" >> "$REPORT"

# Harness 状态（status.sh）
status_out=$(bash "$SCRIPT_DIR/../../../scripts/status.sh" 2>/dev/null || echo "⚠️ status 获取失败")
echo "- Harness status：" >> "$REPORT"
echo "$status_out" | sed 's/^/  /' >> "$REPORT"

echo "" >> "$REPORT"

# ── 任务提醒 ──────────────────────────────────────────────
echo "## 📋 任务提醒" >> "$REPORT"
bash "$SCRIPT_DIR/../../../scripts/task-check.sh" >> "$REPORT" 2>/dev/null || echo "- ⚠️ 任务检查失败" >> "$REPORT"

# ── 月度 Skill 候选检测（每月 1 日）────────────────────────────────
if [ "$TODAY_DAY" = "01" ]; then
  echo "" >> "$REPORT"
  echo "## 🔍 Skill 候选检测" >> "$REPORT"
  bash "$SCRIPT_DIR/summarize-memory.sh" >> "$REPORT" 2>/dev/null || \
    echo "- ⚠️ skill 候选检测失败" >> "$REPORT"
fi

echo "" >> "$REPORT"
echo "_报告生成时间：$(date '+%Y-%m-%d %H:%M:%S')_" >> "$REPORT"
