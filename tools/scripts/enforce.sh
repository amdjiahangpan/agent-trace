#!/usr/bin/env bash
# enforce.sh — 架构守护
# 触发：Claude Code PostToolUse hook（Write 工具写入 skill 或 INDEX.md 后）
# 用法：bash tools/scripts/enforce.sh [<file-path>]
# 无参数时检查所有 skill 和 INDEX.md

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
AT_DIR="$WORKSPACE_ROOT/agent-trace"
TARGET_FILE="${1:-}"
ISSUES=()

# ── 1. INDEX.md 约束检查 ──────────────────────────────────────────────────
check_index_md() {
  local index="$AT_DIR/system/INDEX.md"
  [ -f "$index" ] || return

  local line_count
  line_count=$(wc -l < "$index")
  if [ "$line_count" -gt 120 ]; then
    ISSUES+=("❌ INDEX.md: 行数 ${line_count} 超过 120 行上限（当前 HE 约束），请精简")
  fi

  # 检查是否有段落说明（非表格行，非标题行，非注释行，非空行）
  local paragraph_lines
  paragraph_lines=$(grep -vE "^#|^\||\|---|^>|^$" "$index" | grep -cvE "^[[:space:]]*$" || true)
  if [ "$paragraph_lines" -gt 0 ]; then
    ISSUES+=("⚠️  INDEX.md: 存在 ${paragraph_lines} 行非表格内容（只允许标题、表格行、注释）")
  fi
}

# ── 2. Skill 目录命名约束 ─────────────────────────────────────────────────
check_skill_naming() {
  local skills_dir="$AT_DIR/tools/skills"
  for skill_dir in "$skills_dir"/*/; do
    local name
    name=$(basename "$skill_dir")
    # skill 目录名必须是 kebab-case（小写字母、数字、短横线）
    if ! echo "$name" | grep -qE "^[a-z0-9][a-z0-9-]*$"; then
      ISSUES+=("⚠️  skill 目录名不符合 kebab-case 规范：$name")
    fi
    # 必须有 skill/SKILL.md
    if [ ! -f "$skill_dir/skill/SKILL.md" ]; then
      ISSUES+=("❌ skill[$name]: 缺少 skill/SKILL.md（新格式要求）")
    fi
  done
}

# ── 3. 如果指定了目标文件，只检查相关项 ─────────────────────────────────
if [ -n "$TARGET_FILE" ]; then
  case "$TARGET_FILE" in
    */system/INDEX.md) check_index_md ;;
    */tools/skills/*/skill/SKILL.md) check_skill_naming ;;
    *) exit 0 ;;  # 不相关文件，跳过
  esac
else
  check_index_md
  check_skill_naming
fi

# ── 输出结果 ──────────────────────────────────────────────────────────────
if [ ${#ISSUES[@]} -eq 0 ]; then
  exit 0
else
  echo "🏛️  enforce.sh 发现 ${#ISSUES[@]} 个架构违规："
  for issue in "${ISSUES[@]}"; do
    echo "  $issue"
  done
  exit 1
fi
