#!/usr/bin/env bash
# lib/quality.sh — Quality grade 计算函数库
# Usage: source this file, then call grade_* functions
# 前置依赖：必须先 source lib/config.sh（提供 find_memory_file 函数）

# grade_skills: 扫描所有 skill，返回健康评分
# 输出格式：JSON { "total": N, "stale": N, "grade": "A|B|C|D" }
grade_skills() {
  local skills_dir="$1"
  local total=0 stale=0
  local now
  now=$(date +%s)
  local stale_threshold=$((60 * 86400))  # 60 天

  for skill_md in "$skills_dir"/*/skill/SKILL.md; do
    [ -f "$skill_md" ] || continue
    total=$((total + 1))
    local mtime
    mtime=$(stat -c %Y "$skill_md" 2>/dev/null || echo "$now")
    local age=$(( now - mtime ))
    if [ "$age" -gt "$stale_threshold" ]; then
      if ! grep -q "last-verified:" "$skill_md" 2>/dev/null; then
        stale=$((stale + 1))
      fi
    fi
  done

  local grade="A"
  [ "$total" -gt 0 ] && {
    local stale_pct=$(( stale * 100 / total ))
    [ "$stale_pct" -ge 10 ] && grade="B"
    [ "$stale_pct" -ge 25 ] && grade="C"
    [ "$stale_pct" -ge 50 ] && grade="D"
  }

  echo "{\"total\": $total, \"stale\": $stale, \"grade\": \"$grade\"}"
}

# grade_memory: 检查最近 7 天 memory 完整性
# 输出格式：JSON { "expected": 7, "present": N, "gaps": N, "grade": "A|B|C|D" }
grade_memory() {
  local mem_dir="$1"
  local present=0

  for i in $(seq 0 6); do
    local d
    d=$(date -d "-$i days" +%Y-%m-%d 2>/dev/null) || continue
    local f
    f=$(find_memory_file "$mem_dir" "$d" 2>/dev/null || echo "")
    [ -n "$f" ] && present=$((present + 1))
  done

  local gaps=$((7 - present))
  local grade="A"
  [ "$gaps" -ge 1 ] && grade="B"
  [ "$gaps" -ge 3 ] && grade="C"
  [ "$gaps" -ge 5 ] && grade="D"

  echo "{\"expected\": 7, \"present\": $present, \"gaps\": $gaps, \"grade\": \"$grade\"}"
}

# grade_plans: 检查 exec-plan 健康度
# 输出格式：JSON { "active": N, "zombie": N, "grade": "A|B|C|D" }
grade_plans() {
  local plans_active_dir="$1"
  local active=0 zombie=0
  local now
  now=$(date +%s)

  for plan in "$plans_active_dir"/*.md; do
    [ -f "$plan" ] || continue
    active=$((active + 1))
    local mtime
    mtime=$(stat -c %Y "$plan" 2>/dev/null || echo "$now")
    local age_days=$(( (now - mtime) / 86400 ))
    if [ "$age_days" -gt 14 ]; then
      zombie=$((zombie + 1))
    fi
  done

  local grade="A"
  [ "$zombie" -ge 1 ] && grade="B"
  [ "$zombie" -ge 3 ] && grade="C"

  echo "{\"active\": $active, \"zombie\": $zombie, \"grade\": \"$grade\"}"
}
