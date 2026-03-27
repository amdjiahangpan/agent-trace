#!/usr/bin/env bash
# garden.sh — Harness 垃圾回收
# 触发：session-init.sh（每次会话开始）
# 输出：腐化报告，stdout（写入 session-init 报告）
# 用法：bash tools/scripts/garden.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
AT_DIR="$WORKSPACE_ROOT/agent-trace"

source "$SCRIPT_DIR/lib/config.sh"
source "$SCRIPT_DIR/lib/quality.sh"

ISSUES=()
NOW=$(date +%s)

# ── 1. Skill 腐化扫描 ─────────────────────────────────────────────────────
scan_stale_skills() {
  local skills_dir="$AT_DIR/tools/skills"
  local stale_threshold=$((60 * 86400))

  for skill_md in "$skills_dir"/*/skill/SKILL.md; do
    [ -f "$skill_md" ] || continue
    local name
    name=$(basename "$(dirname "$(dirname "$skill_md")")")
    local mtime
    mtime=$(stat -c %Y "$skill_md" 2>/dev/null || echo "$NOW")
    local age=$(( NOW - mtime ))
    local age_days=$(( age / 86400 ))

    if [ "$age" -gt "$stale_threshold" ] && ! grep -q "last-verified:" "$skill_md" 2>/dev/null; then
      ISSUES+=("⚠️  skill[$name]: ${age_days} 天未更新，建议验证是否仍有效")
    fi
  done
}

# ── 2. Exec-plan 僵尸扫描 ─────────────────────────────────────────────────
scan_zombie_plans() {
  local active_dir="$AT_DIR/tasks/plans/active"
  [ -d "$active_dir" ] || return

  local zombie_threshold=$((14 * 86400))
  for plan in "$active_dir"/*.md; do
    [ -f "$plan" ] || continue
    local name
    name=$(basename "$plan")
    local mtime
    mtime=$(stat -c %Y "$plan" 2>/dev/null || echo "$NOW")
    local age=$(( NOW - mtime ))
    if [ "$age" -gt "$zombie_threshold" ]; then
      local age_days=$(( age / 86400 ))
      ISSUES+=("⚠️  exec-plan[$name]: ${age_days} 天未更新，是否已完成或已放弃？")
    fi
  done
}

# ── 3. Memory 空洞扫描 ────────────────────────────────────────────────────
scan_memory_gaps() {
  local mem_dir="$AT_DIR/memory"
  local gaps=0

  for i in $(seq 1 7); do  # 检查昨天起往前 7 天（不检查今天）
    local d
    d=$(date -d "-$i days" +%Y-%m-%d 2>/dev/null) || continue
    local f
    f=$(find_memory_file "$mem_dir" "$d" 2>/dev/null || echo "")
    [ -z "$f" ] && gaps=$((gaps + 1))
  done

  if [ "$gaps" -ge 3 ]; then
    ISSUES+=("⚠️  memory: 最近 7 天缺失 ${gaps} 天记录")
  fi
}

# ── 4. 调用 cleanup-archive.sh ───────────────────────────────────────────
run_archive_cleanup() {
  local cleanup_script="$SCRIPT_DIR/cleanup-archive.sh"
  [ -x "$cleanup_script" ] && bash "$cleanup_script" --silent 2>/dev/null || true
}

# ── 运行所有扫描 ──────────────────────────────────────────────────────────
scan_stale_skills
scan_zombie_plans
scan_memory_gaps
run_archive_cleanup

# ── 输出结果 ──────────────────────────────────────────────────────────────
if [ ${#ISSUES[@]} -eq 0 ]; then
  echo "✅ 无腐化项"
else
  echo "🌱 garden.sh 发现 ${#ISSUES[@]} 个待处理项："
  for issue in "${ISSUES[@]}"; do
    echo "  $issue"
  done
fi
