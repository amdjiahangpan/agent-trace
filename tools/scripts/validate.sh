#!/usr/bin/env bash
# validate.sh — Harness 机械校验
# 触发：每次会话结束时，由 agent 的结束 hook 调用，或手动执行
# 输出：exit 0（全部通过）或 exit 1（有问题，打印问题列表）
# 用法：bash tools/scripts/validate.sh [--silent]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
AT_DIR="$WORKSPACE_ROOT/agent-trace"
SILENT="${1:-}"
ISSUES=()
TODAY=$(date +%Y-%m-%d)

source "$SCRIPT_DIR/lib/config.sh"

# ── 辅助函数 ──────────────────────────────────────────────────────────────
fail() { ISSUES+=("❌ $1"); }
warn() { ISSUES+=("⚠️  $1"); }

# ── 1. Skill 格式校验 ──────────────────────────────────────────────────────
check_skills() {
  local skills_dir="$AT_DIR/tools/skills"
  for skill_dir in "$skills_dir"/*/; do
    local name
    name=$(basename "$skill_dir")
    local skill_file="$skill_dir/skill/SKILL.md"

    if [ ! -f "$skill_file" ]; then
      fail "skill[$name]: skill/SKILL.md 不存在"
      continue
    fi

    grep -q "^name:" "$skill_file" 2>/dev/null || fail "skill[$name]: 缺少 name: 字段"
    grep -q "^description:" "$skill_file" 2>/dev/null || fail "skill[$name]: 缺少 description: 字段"
    # 触发条件写在 description 里（Use when …）或正文单独一节都算
    grep -qE '^description: *"?Use when|^##+ (When to Use|触发条件|何时使用|什么时候用)' "$skill_file" || \
      fail "skill[$name]: 没写触发条件（description 的 Use when，或「何时使用」一节）"

    if [ -d "$skill_dir/script" ]; then
      for script in "$skill_dir/script"/*.sh; do
        [ -f "$script" ] || continue
        [ -x "$script" ] || fail "skill[$name]: $(basename $script) 不可执行（缺少 chmod +x）"
      done
    fi
  done
}

# ── 2. Memory 格式校验 ────────────────────────────────────────────────────
check_memory() {
  local mem_dir="$AT_DIR/memory"
  local today_file
  today_file=$(find_memory_file "$mem_dir" "$TODAY")

  if [ -z "$today_file" ]; then
    warn "memory: 今日文件 $TODAY.md 不存在（请在会话结束前创建）"
    return
  fi

  grep -qE "^## (任务|今日任务)" "$today_file" 2>/dev/null || \
    fail "memory[$TODAY]: 缺少 '## 任务' 或 '## 今日任务' 节"
  grep -q "^## 完成" "$today_file" 2>/dev/null || \
    warn "memory[$TODAY]: 缺少 '## 完成' 节（有任务未记录完成情况）"
}

# ── 3. Exec-plan 格式校验（仅在 active/ 非空时触发）──────────────────────
check_exec_plans() {
  local active_dir="$AT_DIR/tasks/plans/active"
  [ -d "$active_dir" ] || return 0

  local has_plans=false
  for plan in "$active_dir"/*.md; do
    [ -f "$plan" ] || continue
    has_plans=true
    local name
    name=$(basename "$plan")

    grep -q "^## 验收标准" "$plan" 2>/dev/null || \
      fail "exec-plan[$name]: 缺少 '## 验收标准' 节"

    # mtime > 3 天且全部验收标准未勾选 → 僵尸告警
    local mtime_days
    mtime_days=$(( ( $(date +%s) - $(stat -c %Y "$plan") ) / 86400 ))
    if [ "$mtime_days" -gt 3 ]; then
      if grep -q "^## 验收标准" "$plan" 2>/dev/null; then
        local unchecked
        unchecked=$(awk '/^## 验收标准/{found=1} found && /^- \[ \]/{count++} found && /^## / && !/^## 验收标准/{exit} END{print count+0}' "$plan")
        local checked
        checked=$(awk '/^## 验收标准/{found=1} found && /^- \[x\]/{count++} found && /^## / && !/^## 验收标准/{exit} END{print count+0}' "$plan")
        if [ "$checked" -eq 0 ] && [ "$unchecked" -gt 0 ]; then
          warn "exec-plan[$name]: 已 ${mtime_days} 天未推进，验收标准全部未勾选（僵尸任务？）"
        fi
      fi
    fi
  done
}

# ── 4. INDEX.md cross-link 校验 ───────────────────────────────────────────
check_index_links() {
  local index="$AT_DIR/system/INDEX.md" path
  [ -f "$index" ] || return 0  # INDEX.md 不存在时跳过

  # 路径列里每段反引号是一个路径，一格可以写多个；YYYY 这类占位路径跳过
  while IFS= read -r path; do
    [ -e "$AT_DIR/$path" ] || warn "INDEX.md: 路径不存在 → $path"
  done < <(awk -F'|' '/^\|/ {print $3}' "$index" | grep -oE '`[^`]+`' | tr -d '`' | grep -v YYYY | sort -u)
}

# ── 运行所有检查 ──────────────────────────────────────────────────────────
check_skills
check_memory
check_exec_plans
check_index_links

# ── 输出结果 ──────────────────────────────────────────────────────────────
if [ ${#ISSUES[@]} -eq 0 ]; then
  [ "$SILENT" != "--silent" ] && echo "✅ validate.sh: 全部通过"
  exit 0
else
  echo "🔍 validate.sh 发现 ${#ISSUES[@]} 个问题："
  for issue in "${ISSUES[@]}"; do
    echo "  $issue"
  done
  exit 1
fi
