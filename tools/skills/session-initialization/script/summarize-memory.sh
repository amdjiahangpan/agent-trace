#!/bin/bash
# summarize-memory.sh — 从 daily memory 检测重复工作流，输出 skill 候选
# 支持环境变量覆盖（测试用）：
#   MEMORY_DIR_OVERRIDE     — 覆盖 memory/ 目录路径
#   CANDIDATES_FILE_OVERRIDE — 覆盖 skill-candidates.md 路径
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="${WORKSPACE_ROOT:-$(cd "$SCRIPT_DIR/../../../../.." && pwd)}"
source "$SCRIPT_DIR/../../../scripts/lib/config.sh"

AGENT_TRACE_DIR="$(cd "$SCRIPT_DIR/../../../.." && pwd)"
MEMORY_DIR="${MEMORY_DIR_OVERRIDE:-$(cd "$AGENT_TRACE_DIR/memory" && pwd)}"
CANDIDATES_FILE="${CANDIDATES_FILE_OVERRIDE:-$AGENT_TRACE_DIR/tasks/skill-candidates.md}"

# 动作词表（用于识别工作流模式）
ACTION_WORDS="生成 创建 重命名 同步 更新 提交 推送 部署 修复 配置"

# ── Step 0: 初始化 skill-candidates.md ──────────────────────────────
if [ ! -f "$CANDIDATES_FILE" ]; then
    cat > "$CANDIDATES_FILE" << 'TMPL'
# Skill 候选池

> 由 summarize-memory.sh 自动生成，需人工审批后创建 skill。
> 回复「为 <skill名> 创建 skill」触发 skill-creator 流程。

## 候选项

## 已处理

| 编号 | 工作流 | 处理结果 | 日期 |
|------|--------|---------|------|
TMPL
fi

# ── 工作目录 ─────────────────────────────────────────────────────────
WORK_DIR=$(mktemp -d)
trap 'rm -rf "$WORK_DIR"' EXIT
PAIRS_FILE="$WORK_DIR/pairs.txt"
touch "$PAIRS_FILE"

# ── Step 1+2: 遍历所有 memory 文件，提取 (content, action, filename) ──
while IFS= read -r -d '' mem_file; do
    # 跳过无 ## 完成 节的文件（静默）
    grep -q "^## 完成" "$mem_file" 2>/dev/null || continue

    filename=$(basename "$mem_file")

    # 提取 ## 完成 下的每个 bullet 首行
    awk '/^## 完成/{f=1;next} /^## /{f=0} f && /^- /{sub(/^- /,""); print}' "$mem_file" \
    | while IFS= read -r bullet; do
        [ -z "$bullet" ] && continue

        # 规范化：去除标点，提取长度≥2的词
        tokens=$(echo "$bullet" \
            | sed 's/[（）【】、，。：:()\\/*→←↑↓`]/ /g' \
            | tr ' ' '\n' \
            | awk 'length>=2' \
            | tr '\n' ' ')

        action=""
        content=""
        for tok in $tokens; do
            if echo " $ACTION_WORDS " | grep -qF " $tok "; then
                [ -z "$action" ] && action="$tok"
            else
                [ -z "$content" ] && content="$tok"
            fi
            [ -n "$action" ] && [ -n "$content" ] && break
        done

        # 必须同时有动作词和内容词
        if [ -n "$action" ] && [ -n "$content" ]; then
            echo "${content}|${action}|${filename}"
        fi
    done
done < <(find "$MEMORY_DIR" -name "*.md" -print0 2>/dev/null) >> "$PAIRS_FILE"

# ── Step 3: 统计每个 (content, action) 对的唯一文件数 ───────────────
sort -u "$PAIRS_FILE" \
| awk -F'|' '{
    key = $1 "|" $2
    files[key]++
    content[key] = $1
    action[key]  = $2
} END {
    for (k in files) {
        if (files[k] >= 3) print files[k] "|" content[k] "|" action[k]
    }
}' > "$WORK_DIR/candidates.txt"

# ── Step 4+5: 去重并写入 ────────────────────────────────────────────
ADDED=0
while IFS='|' read -r count content action; do
    # 去重 key = content 关键词（非动作词）
    dedup_key="$content"
    if [ -z "$dedup_key" ]; then
        echo "WARNING: empty dedup_key for ${content}|${action}, skipping" >&2
        continue
    fi

    # 已存在则跳过
    if grep -qF "**去重 key**：${dedup_key}" "$CANDIDATES_FILE" 2>/dev/null; then
        continue
    fi

    # 计算下一个候选编号
    existing=$(grep -c "^### \[候选-" "$CANDIDATES_FILE" 2>/dev/null; true)
    existing="${existing:-0}"
    num=$(printf "%03d" $((existing + 1)))

    # 插入到 ## 已处理 之前
    sed -i "/^## 已处理/i ### [候选-${num}] ${action}+${content}\n- **证据**：memory 中出现 ${count} 次（跨 ${count} 个不同文件）\n- **重复模式**：${action} → ${content}\n- **建议 skill 名**：${content}-workflow\n- **状态**：待审批\n- **去重 key**：${dedup_key}\n" \
        "$CANDIDATES_FILE"

    ADDED=$((ADDED + 1))
done < "$WORK_DIR/candidates.txt"

echo "- Skill 候选检测：新增 ${ADDED} 项，结果见 tasks/skill-candidates.md"
