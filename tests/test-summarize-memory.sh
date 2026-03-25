#!/bin/bash
# T2: summarize-memory.sh 正确性验证
# 运行: bash agent-trace/tests/test-summarize-memory.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SUMMARIZE="$SCRIPT_DIR/../tools/scripts/summarize-memory.sh"

PASS=0; FAIL=0
assert() {
    local desc="$1"; local condition="$2"
    if eval "$condition" 2>/dev/null; then
        echo "  ✅ $desc"; PASS=$((PASS+1))
    else
        echo "  ❌ $desc"; FAIL=$((FAIL+1))
    fi
}

# ── Setup ──────────────────────────────────────────────────────────────
WORK=$(mktemp -d)
MEM="$WORK/memory"
TASKS="$WORK/tasks"
mkdir -p "$MEM" "$TASKS"
CANDIDATES="$TASKS/skill-candidates.md"

# Plant 3 memory files with same pattern: 生成（动作词） + 周报（内容词）
# 注意：动词和名词之间必须有空格，脚本按空格分词后再匹配 ACTION_WORDS
for i in 01 02 03; do
    cat > "$MEM/2026-03-${i}.md" << EOF
# 2026-03-${i}

## 完成
- 生成 周报 notes/reports/weekly/2026-W1${i}.md

## 修改文件
- notes/reports/weekly/2026-W1${i}.md
EOF
done

# Plant a one-off task (should NOT become candidate - only 1 file)
# 配置（动作词）+ 证书（内容词）：只出现 1 次，不达阈值
cat > "$MEM/2026-03-04.md" << 'EOF'
# 2026-03-04

## 完成
- 配置 证书 路径修复

## 修改文件
- ~/.ca-certs/corp.pem
EOF

# Plant file WITHOUT ## 完成 section (should be silently skipped)
cat > "$MEM/2026-03-05.md" << 'EOF'
# 2026-03-05

## 任务
- 查看日程
EOF

echo "=== T2a: 候选生成 ==="
MEMORY_DIR_OVERRIDE="$MEM" CANDIDATES_FILE_OVERRIDE="$CANDIDATES" \
    bash "$SUMMARIZE" > /dev/null 2>&1

assert "候选文件已创建" "[ -f '$CANDIDATES' ]"
assert "检测到周报候选项（content 关键词）" "grep -q '周报' '$CANDIDATES'"
assert "候选状态为待审批" "grep -q '待审批' '$CANDIDATES'"

echo "=== T2b: 去重验证 ==="
count_before=$(grep -c "候选-" "$CANDIDATES" 2>/dev/null || echo 0)
MEMORY_DIR_OVERRIDE="$MEM" CANDIDATES_FILE_OVERRIDE="$CANDIDATES" \
    bash "$SUMMARIZE" > /dev/null 2>&1
count_after=$(grep -c "候选-" "$CANDIDATES" 2>/dev/null || echo 0)
assert "重复运行不新增候选" "[ '$count_before' = '$count_after' ]"

echo "=== T2c: 过滤验证 ==="
assert "单次任务(证书)不产生候选" "! grep -q '证书' '$CANDIDATES'"

echo "=== T2d: 无## 完成节文件静默跳过 ==="
# 在运行中已植入一个无 ## 完成 节的文件（2026-03-05.md），验证无崩溃
MEMORY_DIR_OVERRIDE="$MEM" CANDIDATES_FILE_OVERRIDE="$CANDIDATES" \
    bash "$SUMMARIZE" > /dev/null 2>&1
exit_code=$?
assert "无## 完成节的文件被跳过（无报错）" "[ '$exit_code' -eq 0 ]"

# ── Cleanup ──────────────────────────────────────────────────────────
rm -rf "$WORK"

echo ""
echo ""
echo "T2 结果: ${PASS} 通过 / ${FAIL} 失败"
[ "$FAIL" -eq 0 ] || exit 1
