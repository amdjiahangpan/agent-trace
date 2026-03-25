#!/bin/bash
# T3: session-init.sh 月度触发验证
# 运行: bash agent-trace/tests/test-session-init-monthly.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SESSION_INIT="$SCRIPT_DIR/../tools/scripts/session-init.sh"
REPORT="/tmp/agent-trace-report-t3.md"

PASS=0; FAIL=0
assert() {
    local desc="$1"; local condition="$2"
    if eval "$condition" 2>/dev/null; then
        echo "  ✅ $desc"; PASS=$((PASS+1))
    else
        echo "  ❌ $desc"; FAIL=$((FAIL+1))
    fi
}

echo "=== T3a: 月初触发（day=01）==="
REPORT_OVERRIDE="$REPORT" TODAY_DAY_OVERRIDE="01" \
    bash "$SESSION_INIT" > /dev/null 2>&1 || true
assert "月初时报告含 skill 候选检测行" "grep -q 'Skill 候选' '$REPORT' 2>/dev/null"

echo "=== T3b: 非月初不触发（day=15）==="
rm -f "$REPORT"
REPORT_OVERRIDE="$REPORT" TODAY_DAY_OVERRIDE="15" \
    bash "$SESSION_INIT" > /dev/null 2>&1 || true
assert "非月初时不含 skill 候选检测行" "! grep -q 'Skill 候选' '$REPORT' 2>/dev/null"

rm -f "$REPORT"
echo ""
echo "T3 结果: ${PASS} 通过 / ${FAIL} 失败"
[ "$FAIL" -eq 0 ] || exit 1
