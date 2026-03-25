#!/bin/bash
# sync-skills.sh — 同步 tools/skills/ 模板 → ~/.claude/skills/ 运行时目录
#
# 用途：将项目技能模板（留档/分享）同步到 Claude 自动发现目录
# 调用时机：会话初始化时由 CLAUDE.md 指引执行，或用户创建新 skill 后手动触发
#
# 用法：
#   ./tools/scripts/sync-skills.sh          # 同步（仅拷贝新增/更新的）
#   ./tools/scripts/sync-skills.sh --check  # 预览，不修改任何文件
#   ./tools/scripts/sync-skills.sh --force  # 强制重新拷贝所有 skill

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="$(cd "$SCRIPT_DIR/../skills" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
CLAUDE_SKILLS_DIR="$WORKSPACE_ROOT/.claude/skills"

CHECK_ONLY=false
FORCE=false

for arg in "$@"; do
  case "$arg" in
    --check) CHECK_ONLY=true ;;
    --force) FORCE=true ;;
  esac
done

mkdir -p "$CLAUDE_SKILLS_DIR"

synced=0
skipped=0

# Collect all skills: new format (*/skill/SKILL.md) takes precedence over old format (*.md)
declare -A skill_files

# Old format: tools/skills/<name>.md
for skill_file in "$SKILLS_DIR"/*.md; do
  [[ -f "$skill_file" ]] || continue
  filename=$(basename "$skill_file")
  [[ "$filename" == "README.md" ]] && continue
  skill_name="${filename%.md}"
  skill_files["$skill_name"]="$skill_file"
done

# New format: tools/skills/<name>/skill/SKILL.md (overwrites old if both exist)
for skill_file in "$SKILLS_DIR"/*/skill/SKILL.md; do
  [[ -f "$skill_file" ]] || continue
  skill_name=$(basename "$(dirname "$(dirname "$skill_file")")")
  skill_files["$skill_name"]="$skill_file"
done

# Process all collected skills
for skill_name in "${!skill_files[@]}"; do
  skill_file="${skill_files[$skill_name]}"
  target_dir="$CLAUDE_SKILLS_DIR/$skill_name"
  target_file="$target_dir/SKILL.md"

  needs_sync=false
  if [[ ! -f "$target_file" ]]; then
    needs_sync=true
    reason="new"
  elif $FORCE; then
    needs_sync=true
    reason="forced"
  elif [[ "$skill_file" -nt "$target_file" ]]; then
    needs_sync=true
    reason="updated"
  fi

  if $needs_sync; then
    if $CHECK_ONLY; then
      echo "  → would sync [$reason]: $skill_name"
    else
      mkdir -p "$target_dir"
      cp "$skill_file" "$target_file"
      echo "  ✓ synced [$reason]: $skill_name"
    fi
    synced=$((synced + 1))
  else
    skipped=$((skipped + 1))
  fi
done

if $CHECK_ONLY; then
  echo "sync-skills [check]: $synced would be updated, $skipped already up to date"
else
  echo "sync-skills: $synced updated, $skipped already up to date"
fi
