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
TODAY_DOW="${TODAY_DOW_OVERRIDE:-$(date +%u)}"
TODAY=$(date +%Y-%m-%d)
YESTERDAY=$(date -d "yesterday" +%Y-%m-%d)
MEMORY_DIR="$(cd "$SCRIPT_DIR/../../../../memory" && pwd)"
SKILLS_DIR="$WORKSPACE_ROOT/agent-trace/tools/skills"

> "$REPORT"

# ── 记忆状态 ──────────────────────────────────────────────
echo "## 🧠 记忆状态" >> "$REPORT"

# 先归档，下面报告的才是归位后的路径
archive_out=$(bash "$SCRIPT_DIR/archive-memory.sh" 2>&1) || archive_out="⚠️ 失败：$(tail -n 1 <<< "$archive_out")"

today_file=$(find_memory_file "$MEMORY_DIR" "$TODAY")
if [ -n "$today_file" ]; then
  echo "- 今日记忆：$TODAY.md（已存在，路径: ${today_file#$MEMORY_DIR/}）" >> "$REPORT"
else
  today_file=$(memory_path "$MEMORY_DIR" "$TODAY")
  mkdir -p "$(dirname "$today_file")"
  echo "- 今日记忆：不存在，创建到 agent-trace/memory/${today_file#$MEMORY_DIR/}" >> "$REPORT"
fi

yesterday_file=$(find_memory_file "$MEMORY_DIR" "$YESTERDAY")
if [ -n "$yesterday_file" ]; then
  echo "- 昨日记忆：$YESTERDAY.md（可读，路径: ${yesterday_file#$MEMORY_DIR/}）" >> "$REPORT"
else
  echo "- 昨日记忆：$YESTERDAY.md（不存在）" >> "$REPORT"
fi

echo "- 归档：$archive_out" >> "$REPORT"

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

# 日志里新记的环境问题，等 agent 写进 PLAYBOOK.instance.md
env_out=$(bash "$SCRIPT_DIR/env-signal-scan.sh" 2>&1) || env_out="- ⚠️ 扫描失败：$(tail -n 1 <<< "$env_out")"
if [ -n "$env_out" ]; then
  echo "## 🧩 新的环境问题（按 session-initialization 的 Step 2 处理）" >> "$REPORT"
  echo "$env_out" >> "$REPORT"
  echo "" >> "$REPORT"
fi

# ── 任务提醒 ──────────────────────────────────────────────
echo "## 📋 任务提醒" >> "$REPORT"
bash "$SCRIPT_DIR/../../../scripts/task-check.sh" >> "$REPORT" 2>/dev/null || echo "- ⚠️ 任务检查失败" >> "$REPORT"

echo "" >> "$REPORT"
echo "## 🖥️ 看板" >> "$REPORT"
dash_out=$(timeout 60 python3 "$SCRIPT_DIR/../../../scripts/dashboard.py" --ensure-server 2>&1) || dash_out="⚠️ 看板生成失败：$(tail -n 1 <<< "$dash_out")"
echo "$dash_out" | sed 's/^/- /' >> "$REPORT"

# 在看板上点的完成 / 撤销，还没经过 hook: todo-change 的 skill
TODO_CHANGES="$WORKSPACE_ROOT/agent-trace/tasks/todo-changes.md"
if [ -s "$TODO_CHANGES" ]; then
  echo "" >> "$REPORT"
  echo "## 🔔 看板改动待同步（按 task-management 的「本地同步」处理）" >> "$REPORT"
  cat "$TODO_CHANGES" >> "$REPORT"
fi

echo "" >> "$REPORT"
echo "## 🔁 周期提醒" >> "$REPORT"
if [ "$TODAY_DOW" = "1" ]; then
  echo "- 周一已触发：建议使用 weekly-report 生成周报 → notes/reports/weekly/$(date -d '7 days ago' +%G)-W$(date -d '7 days ago' +%V)-$(date +%m-%d).md" >> "$REPORT"
fi
if [ "$TODAY_DAY" = "01" ]; then
  echo "- 月初已触发：建议使用 monthly-report 生成月报 → notes/reports/monthly/$(date -d "$(date +%Y-%m-01) -1 day" +%Y-%m).md" >> "$REPORT"
  echo "" >> "$REPORT"
  echo "## 🔍 Skill 候选检测" >> "$REPORT"
  bash "$SCRIPT_DIR/summarize-memory.sh" >> "$REPORT" 2>/dev/null || \
    echo "- ⚠️ skill 候选检测失败" >> "$REPORT"
fi

# ── Follow-up 合作对象（recurring.md 里有这一节才打印；1/16 日为半月跟进日）──────
RECURRING="$WORKSPACE_ROOT/agent-trace/tasks/recurring.md"
if grep -q '^### Follow-up 合作对象' "$RECURRING" 2>/dev/null; then
  echo "" >> "$REPORT"
  echo "## 🤝 Follow-up 合作对象" >> "$REPORT"
  if [ "$TODAY_DAY" = "01" ] || [ "$TODAY_DAY" = "16" ]; then
    echo "- ⚠️ 今日为半月跟进日：逐一确认合作进展，记录反馈" >> "$REPORT"
  fi
  followup=$(awk '/^### Follow-up 合作对象/{f=1;next} f&&/^#/{exit} f&&/^[[:space:]]*\|/{sub(/^[[:space:]]+/,"");print}' "$RECURRING")
  echo "${followup:-- ⚠️ 未能从 tasks/recurring.md 提取 Follow-up 清单}" >> "$REPORT"
fi

# ── 本地来源：frontmatter 里声明 hook: session-init 的 skill ──
sources=$(grep -lE '^ +hook: *session-init[[:space:]]*$' "$SKILLS_DIR"/*/skill/SKILL.md 2>/dev/null || true)
if [ -n "$sources" ]; then
  echo "" >> "$REPORT"
  echo "## 🔌 本地来源（逐个 Read 并照做，见 session-initialization 的 Step 6）" >> "$REPORT"
  echo "${sources//"$WORKSPACE_ROOT/"/- }" >> "$REPORT"
fi

if [ -d "$SKILLS_DIR" ]; then
  echo "" >> "$REPORT"
  echo "## 📋 今日可用 Skill（说名称即可启用）" >> "$REPORT"
  while IFS= read -r skill_file; do
    name=$(grep -m1 '^name:' "$skill_file" | sed 's/^name:[[:space:]]*//')
    desc=$(grep -m1 '^description:' "$skill_file" | sed 's/^description:[[:space:]]*//')
    if [ -n "$name" ]; then
      desc=$(LC_ALL=C.UTF-8 bash -c 'printf "%s" "${1:0:60}"' _ "$desc")
      printf '  %s — %s\n' "$name" "$desc" >> "$REPORT"
    fi
  done < <(find "$SKILLS_DIR" -path '*/skill/SKILL.md' | sort)
  echo "💡 说 skill 名称直接激活；我也会在对话中识别任务类型主动建议。" >> "$REPORT"
fi

echo "" >> "$REPORT"
echo "_报告生成时间：$(date '+%Y-%m-%d %H:%M:%S')_" >> "$REPORT"
