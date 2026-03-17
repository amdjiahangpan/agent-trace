#!/bin/bash
# task-check.sh — 检查 tasks/todo.md 待办 + recurring.md 周期任务触发
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASKS_DIR="${TASKS_DIR:-$(cd "$SCRIPT_DIR/../../tasks" && pwd)}"
TODO="$TASKS_DIR/todo.md"

DAY_OF_WEEK=$(date +%u)   # 1=Monday
DAY_OF_MONTH=$(date +%-d)  # 去前导零

# 统计待办和 agent 标记数
todo_count=0
agent_count=0
if [ -f "$TODO" ]; then
  todo_count=$(grep -c '^- \[ \]' "$TODO" 2>/dev/null || true)
  agent_count=$(grep -c '^- \[ \].*\[agent:' "$TODO" 2>/dev/null || true)
fi

echo "- [今日] ${todo_count} 个待办，${agent_count} 个 [agent:*] 标记"

# 周期任务触发
[ "$DAY_OF_WEEK" = "1" ] && echo "- [周期] 今天是周一 → 生成周报提醒（notes/reports/weekly/）"
[ "$DAY_OF_MONTH" = "1" ] && echo "- [周期] 今天是月初 → 生成月度总结（notes/reports/monthly/）"
{ [ "$DAY_OF_MONTH" = "1" ] || [ "$DAY_OF_MONTH" = "16" ]; } && \
  echo "- [周期] Follow-up 合作对象提醒"

# boss-signal 积累检查
MEMORY_DIR="$(cd "$SCRIPT_DIR/../../memory" && pwd)"
boss_count=$(grep -r '\[boss-signal\]' "$MEMORY_DIR/" 2>/dev/null | wc -l || echo 0)
if [ "$boss_count" -ge 5 ]; then
  echo "- ⚠️ 检测到 ${boss_count} 个 boss-signal → 建议运行 /boss-signal-protocol"
fi
