#!/usr/bin/env bash
# status.sh — Harness 系统可见性 Dashboard
# 输出 Agent 可解析的系统状态（Markdown 格式）
# 用法：bash tools/scripts/status.sh [--json]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
AT_DIR="$WORKSPACE_ROOT/agent-trace"
FORMAT="${1:-}"

source "$SCRIPT_DIR/lib/config.sh"
source "$SCRIPT_DIR/lib/quality.sh"

TODAY=$(date +%Y-%m-%d)
MEMORY_DIR="$AT_DIR/memory"

# ── 收集数据 ──────────────────────────────────────────────────────────────
skill_grade=$(grade_skills "$AT_DIR/tools/skills")
skill_total=$(echo "$skill_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['total'])")
skill_stale=$(echo "$skill_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['stale'])")
skill_g=$(echo "$skill_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['grade'])")

mem_grade=$(grade_memory "$MEMORY_DIR")
mem_present=$(echo "$mem_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['present'])")
mem_gaps=$(echo "$mem_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['gaps'])")
mem_g=$(echo "$mem_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['grade'])")

plan_grade=$(grade_plans "$AT_DIR/tasks/plans/active")
plan_active=$(echo "$plan_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['active'])")
plan_zombie=$(echo "$plan_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['zombie'])")
plan_g=$(echo "$plan_grade" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['grade'])")

boss_signals=$(grep -r "\[boss-signal\]" "$AT_DIR/memory/" 2>/dev/null | wc -l || echo 0)

# ── 输出 ──────────────────────────────────────────────────────────────────
if [ "$FORMAT" = "--json" ]; then
  python3 -c "
import json
print(json.dumps({
  'today': '$TODAY',
  'skills': {'total': $skill_total, 'stale': $skill_stale, 'grade': '$skill_g'},
  'memory': {'present_7d': $mem_present, 'gaps': $mem_gaps, 'grade': '$mem_g'},
  'plans': {'active': $plan_active, 'zombie': $plan_zombie, 'grade': '$plan_g'},
  'boss_signals': $boss_signals
}, indent=2))
"
else
  echo "## Harness Status — $TODAY"
  echo ""
  echo "| 维度 | 状态 | Grade |"
  echo "|------|------|-------|"
  echo "| Skills ($skill_total 个) | ${skill_stale} 个 stale | $skill_g |"
  echo "| Memory (近 7 天) | ${mem_present}/7 天有记录 | $mem_g |"
  echo "| Exec-plans | ${plan_active} 个 active，${plan_zombie} 个 zombie | $plan_g |"
  echo "| BOSS 信号 | 累计 ${boss_signals} 条 | — |"
fi
