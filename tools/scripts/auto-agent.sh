#!/bin/bash
# auto-agent.sh — 扫描 todo.md 中 [agent:*] 标记，输出启动建议
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TODO="${TODO:-$(cd "$SCRIPT_DIR/../../tasks" && pwd)/todo.md}"

[ -f "$TODO" ] || { echo "ERROR: todo.md 不存在：$TODO" >&2; exit 1; }

count=0
while IFS= read -r line; do
  # 只处理未完成的 agent 标记行
  if [[ "$line" =~ ^'- [ ]'.*'[agent:' ]]; then
    role=$(echo "$line" | grep -oP '\[agent:\K[a-z]+' | head -1)
    echo "💡 检测到 [agent:$role] 任务："
    echo "   $line"
    echo "   启动命令：bash agent-trace/tools/scripts/agent-spawn.sh --role $role"
    echo ""
    ((count++)) || true
  fi
done < "$TODO"

if [ "$count" -eq 0 ]; then
  echo "✅ 当前无待处理的 [agent:*] 任务"
fi
