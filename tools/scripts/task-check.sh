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

# boss-signal 积累检查（只统计上次整理日期之后的新增信号）
MEMORY_DIR="$(cd "$SCRIPT_DIR/../../memory" && pwd)"
RECURRING="$TASKS_DIR/recurring.md"

# 从 recurring.md 提取上次 BOSS 整理日期（格式：YYYY-MM-DD）
last_boss_date=""
if [ -f "$RECURRING" ]; then
  last_boss_date=$(grep -oP 'BOSS 画像整理\s*\|\s*\K[0-9]{4}-[0-9]{2}-[0-9]{2}' "$RECURRING" 2>/dev/null | head -1 || true)
fi

# 统计上次整理日期之后（不含当天）新增的 boss-signal
boss_count=0
if [ -n "$last_boss_date" ]; then
  # 只扫描文件名中日期 > last_boss_date 的 memory 文件
  while IFS= read -r -d '' f; do
    fname=$(basename "$f" .md)
    # 文件名格式 YYYY-MM-DD，字符串比较即可（ISO 8601 可直接比较）
    if [[ "$fname" > "$last_boss_date" ]]; then
      cnt=$(grep -c '\[boss-signal\]' "$f" 2>/dev/null || true)
      boss_count=$((boss_count + cnt))
    fi
  done < <(find "$MEMORY_DIR" -name "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md" -print0 2>/dev/null)
else
  # 无整理记录，回退到全量统计
  boss_count=$(grep -r '\[boss-signal\]' "$MEMORY_DIR/" 2>/dev/null | wc -l || echo 0)
fi

if [ "$boss_count" -ge 5 ]; then
  echo "- ⚠️ 检测到 ${boss_count} 个未整理 boss-signal（${last_boss_date} 之后）→ 建议运行 /boss-signal-protocol"
elif [ "$boss_count" -gt 0 ]; then
  echo "- boss-signal：${last_boss_date} 后新增 ${boss_count} 条（未达整理阈值）"
fi

# schedule.md 过期状态自动更新
SCHEDULE="$TASKS_DIR/schedule.md"
TODAY=$(date +%Y-%m-%d)

if [ -f "$SCHEDULE" ]; then
  updated=$(python3 - "$SCHEDULE" "$TODAY" <<'PYEOF'
import sys, re

schedule_path, today = sys.argv[1], sys.argv[2]
updated = 0

with open(schedule_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    # 只处理含"| 待 |"的表格行
    if '| 待 |' in line:
        # 提取行首第一个 YYYY-MM-DD（事件日期，可能是范围如 2026-03-17~19 取开始日期）
        m = re.search(r'(\d{4}-\d{2}-\d{2})', line)
        if m and m.group(1) < today:
            line = line.replace('| 待 |', '| ⏭ 已过 |', 1)
            updated += 1
    new_lines.append(line)

with open(schedule_path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(updated)
PYEOF
)
  if [ "${updated:-0}" -gt 0 ]; then
    echo "- [日程] 自动标记 ${updated} 条过期事件为 ⏭ 已过"
  fi
fi

# 最近日程：打印事件日 ≥ 今日-14 天的条目（含未来全部），今日事件 / 今日提醒高亮
if [ -f "$SCHEDULE" ]; then
  echo ""
  echo "## 📅 最近日程（$(date -d '14 days ago' +%Y-%m-%d) 起）"
  python3 - "$SCHEDULE" "$TODAY" "$(date -d '14 days ago' +%Y-%m-%d)" <<'PYEOF'
import sys, re

schedule_path, today, since = sys.argv[1:4]
rows = []
with open(schedule_path, encoding='utf-8') as f:
    for line in f:
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        m = re.match(r'\d{4}-\d{2}-\d{2}', cells[0]) if len(cells) >= 6 else None
        if m and m.group(0) >= since:
            rows.append((m.group(0), cells))

if not rows:
    print("- 无")
else:
    print("| 日期 | 事件 | 地点 | 提醒日 | 状态 | 备注 |")
    print("|------|------|------|--------|------|------|")
    for start, c in sorted(rows, key=lambda r: r[0]):
        flag = " ⚠️ 今日" if start == today else (" 🔔 今日提醒" if c[3] == today else "")
        print(f"| {c[0]}{flag} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | {c[5]} |")
PYEOF
fi
