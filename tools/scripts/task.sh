#!/bin/bash
# task.sh — 统一任务 CLI
# 用法: task.sh <add|done|list|suggest-agents> [参数]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TODO="${TODO:-$(cd "$SCRIPT_DIR/../../tasks" && pwd)/todo.md}"

usage() {
  echo "用法: task.sh <add|done|list|suggest-agents> [参数]"
  echo "  add \"任务描述\" [--agent developer|reviewer|researcher]"
  echo "  done <序号>       # 标记第N个未完成任务为完成"
  echo "  list [--agent]    # 列出未完成任务（--agent 只显示 agent 标记项）"
  echo "  suggest-agents    # 扫描 [agent:*] 标记，输出启动建议"
  echo "  runtime helper    # 见 tools/scripts/task-runtime.py create --goal ... --output ..."
  echo "  trace helper      # 见 tools/scripts/task-runtime.py build-trace --input ... --output ..."
  echo "  compact helper    # 见 tools/scripts/task-runtime.py compact-light --input ... --output ..."
  echo "  promote helper    # 见 tools/scripts/task-runtime.py promote-asset --input ... --output ..."
  echo "  consume helper    # 见 tools/scripts/task-runtime.py consume-assets --task ... --registry ... --output ..."
  echo "  feedback helper   # 见 tools/scripts/task-runtime.py emit-feedback --task ... --feedback ... --output ..."
  echo "  policy helper     # 见 tools/scripts/task-runtime.py apply-feedback-policy --feedback-signals ... --registry ... --signals-output ... --registry-output ..."
  exit 1
}

cmd="${1:-}"
[ -z "$cmd" ] && usage

case "$cmd" in
  add)
    shift
    desc=""
    agent_tag=""
    while [ $# -gt 0 ]; do
      case "$1" in
        --agent) agent_tag="[agent:$2]"; shift 2 ;;
        *) desc="$1"; shift ;;
      esac
    done
    [ -z "$desc" ] && { echo "ERROR: 请提供任务描述" >&2; exit 1; }
    if [ -n "$agent_tag" ]; then
      echo "- [ ] $agent_tag $desc" >> "$TODO"
    else
      echo "- [ ] $desc" >> "$TODO"
    fi
    echo "✅ 已添加：$desc"
    ;;

  done)
    shift
    lineno="${1:-}"
    [ -z "$lineno" ] && { echo "ERROR: 请提供序号" >&2; exit 1; }
    count=0
    tmp=$(mktemp)
    changed=false
    while IFS= read -r line; do
      if [[ "$line" =~ ^'- [ ]' ]]; then
        ((count++)) || true
        if [ "$count" -eq "$lineno" ]; then
          line="${line/- \[ \]/- [x]}"
          changed=true
        fi
      fi
      echo "$line"
    done < "$TODO" > "$tmp"
    mv "$tmp" "$TODO"
    $changed && echo "✅ 已完成第 $lineno 项" || echo "⚠️ 未找到第 $lineno 个未完成任务"
    ;;

  list)
    shift
    agent_only=false
    [ "${1:-}" = "--agent" ] && agent_only=true
    count=0
    [ -f "$TODO" ] || { echo "（todo.md 为空）"; exit 0; }
    while IFS= read -r line; do
      if [[ "$line" =~ ^'- [ ]' ]]; then
        ((count++)) || true
        if $agent_only; then
          [[ "$line" == *"[agent:"* ]] && echo "$count. $line"
        else
          echo "$count. $line"
        fi
      fi
    done < "$TODO"
    [ "$count" -eq 0 ] && echo "（无待办任务）" || true
    ;;

  suggest-agents)
    has_any=false
    [ -f "$TODO" ] || { echo "✅ todo.md 不存在"; exit 0; }
    while IFS= read -r line; do
      if [[ "$line" =~ ^'- [ ]'.*'[agent:' ]]; then
        role=$(echo "$line" | grep -oP '\[agent:\K[a-z]+' | head -1)
        echo "💡 建议启动 $role agent："
        echo "   任务：$line"
        echo "   命令：bash agent-trace/tools/scripts/agent-spawn.sh --role $role"
        echo ""
        has_any=true
      fi
    done < "$TODO"
    $has_any || echo "✅ 当前无 [agent:*] 标记任务"
    ;;

  *) usage ;;
esac
