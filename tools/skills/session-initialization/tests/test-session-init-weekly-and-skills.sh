#!/bin/bash
# T4: session-init.sh 周一触发与 skill 菜单验证
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SESSION_INIT="$SCRIPT_DIR/../script/session-init.sh"
REPORT="/tmp/agent-trace-report-t4.md"

PASS=0; FAIL=0
assert() {
    local desc="$1"; local condition="$2"
    if eval "$condition" 2>/dev/null; then
        echo "  ✅ $desc"; PASS=$((PASS+1))
    else
        echo "  ❌ $desc"; FAIL=$((FAIL+1))
    fi
}

echo "=== T4a: 周一触发 weekly-report 提醒 ==="
REPORT_OVERRIDE="$REPORT" TODAY_DOW_OVERRIDE="1" TODAY_DAY_OVERRIDE="31" \
    bash "$SESSION_INIT" > /dev/null 2>&1 || true
assert "周一时报告含 weekly-report 提醒" "grep -q '建议使用 weekly-report 生成周报' '$REPORT' 2>/dev/null"
assert "技能菜单含 weekly-report" "grep -q 'weekly-report' '$REPORT' 2>/dev/null"
assert "技能菜单含 monthly-report" "grep -q 'monthly-report' '$REPORT' 2>/dev/null"

echo "=== T4b: 非周一不触发 weekly-report 提醒 ==="
rm -f "$REPORT"
REPORT_OVERRIDE="$REPORT" TODAY_DOW_OVERRIDE="3" TODAY_DAY_OVERRIDE="31" \
    bash "$SESSION_INIT" > /dev/null 2>&1 || true
assert "非周一时不含 weekly-report 提醒" "! grep -q '建议使用 weekly-report 生成周报' '$REPORT' 2>/dev/null"

rm -f "$REPORT"
echo ""
echo "T4 结果: ${PASS} 通过 / ${FAIL} 失败"
[ "$FAIL" -eq 0 ] || exit 1
