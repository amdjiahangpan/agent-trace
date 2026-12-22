#!/bin/bash
# sync-skills.sh — 把 tools/skills/ 里的 skill 发到各家 agent 的发现目录
#
# 源只有一份：tools/skills/<name>/skill/SKILL.md。目标都在工作区根目录下：
#   .agents/skills/   Codex、Gemini CLI、OpenCode 等
#   .claude/skills/   Claude Code
# 调用时机：会话初始化时自动执行，或新建、修改 skill 后手动执行。
#
# 用法：
#   ./tools/scripts/sync-skills.sh          # 同步（仅拷贝内容不同的）
#   ./tools/scripts/sync-skills.sh --check  # 预览，不修改任何文件
#   ./tools/scripts/sync-skills.sh --force  # 强制重新拷贝所有 skill

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="$(cd "$SCRIPT_DIR/../skills" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
TARGETS=(.agents/skills .claude/skills)

CHECK_ONLY=false
FORCE=false

for arg in "$@"; do
  case "$arg" in
    --check) CHECK_ONLY=true ;;
    --force) FORCE=true ;;
  esac
done

synced=0
skipped=0

for skill_file in "$SKILLS_DIR"/*/skill/SKILL.md; do
  [[ -f "$skill_file" ]] || continue
  skill_name=$(basename "$(dirname "$(dirname "$skill_file")")")

  for target in "${TARGETS[@]}"; do
    target_file="$WORKSPACE_ROOT/$target/$skill_name/SKILL.md"

    if [[ ! -f "$target_file" ]]; then
      reason="new"
    elif $FORCE; then
      reason="forced"
    elif ! cmp -s "$skill_file" "$target_file"; then
      reason="updated"
    else
      skipped=$((skipped + 1))
      continue
    fi

    if $CHECK_ONLY; then
      echo "  → would sync [$reason]: $target/$skill_name"
    else
      mkdir -p "$(dirname "$target_file")"
      cp "$skill_file" "$target_file"
      echo "  ✓ synced [$reason]: $target/$skill_name"
    fi
    synced=$((synced + 1))
  done
done

if $CHECK_ONLY; then
  echo "sync-skills [check]: $synced would be updated, $skipped already up to date"
else
  echo "sync-skills: $synced updated, $skipped already up to date"
fi
