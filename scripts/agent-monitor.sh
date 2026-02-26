#!/usr/bin/env bash
# agent-monitor.sh - 检查所有 Agent 状态和未读消息
# Usage: ./scripts/agent-monitor.sh [--watch]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/lib/config.sh"

WATCH_MODE=false
if [[ "${1:-}" == "--watch" ]]; then
    WATCH_MODE=true
fi

# ── 颜色定义 ────────────────────────────────────────────────────────────
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

# ── 单次监控函数 ──────────────────────────────────────────────────────────
run_monitor() {
    clear
    echo -e "${BOLD}${BLUE}═══════════════════════════════════════════════════${RESET}"
    echo -e "${BOLD}${BLUE}  🤖 Claude Assistant - Agent Monitor${RESET}"
    echo -e "${BOLD}${BLUE}  $(date '+%Y-%m-%d %H:%M:%S')${RESET}"
    echo -e "${BOLD}${BLUE}═══════════════════════════════════════════════════${RESET}"
    echo ""

    # 检查注册表是否存在
    if [[ ! -f "$CA_AGENTS_REGISTRY" ]]; then
        echo -e "  ${YELLOW}暂无运行中的 Agent${RESET}"
        echo -e "  使用 ${CYAN}./scripts/queue-init.sh${RESET} 创建任务"
        echo -e "  使用 ${CYAN}./scripts/agent-spawn.sh${RESET} 生成 Agent"
        return
    fi

    # 解析注册表并显示状态（含 Stalled 检测）
    CA_AGENTS_REGISTRY="$CA_AGENTS_REGISTRY" \
    CA_STALL_TIMEOUT_SECONDS="$CA_STALL_TIMEOUT_SECONDS" \
    CA_SCRIPT_DIR="$SCRIPT_DIR" \
    python3 - <<'PYEOF'
import json, os, sys

# 引入共享库
script_dir = os.environ['CA_SCRIPT_DIR']
sys.path.insert(0, os.path.join(script_dir, 'lib'))
from agent_status import get_agent_status

GREEN  = '\033[0;32m'
YELLOW = '\033[1;33m'
RED    = '\033[0;31m'
BLUE   = '\033[0;34m'
CYAN   = '\033[0;36m'
BOLD   = '\033[1m'
RESET  = '\033[0m'

agents_file   = os.environ['CA_AGENTS_REGISTRY']
stall_timeout = int(os.environ.get('CA_STALL_TIMEOUT_SECONDS', '600'))

with open(agents_file, 'r', encoding='utf-8') as f:
    registry = json.load(f)

agents = registry.get('agents', [])

if not agents:
    print(f'  {YELLOW}暂无 Agent 记录{RESET}')
    sys.exit(0)

running_count   = 0
completed_count = 0
stalled_count   = 0
total_unread    = 0

for agent in agents:
    agent_id = agent['agent_id']
    role     = agent.get('role', 'unknown')
    task_id  = agent.get('task_id', 'unknown')

    st = get_agent_status(agent, stall_timeout)
    is_alive        = st['is_alive']
    is_stalled      = st['is_stalled']
    unread_count    = st['unread_count']
    unread_messages = st['unread_msgs']
    total_unread   += unread_count

    # ── 确定显示状态
    if is_alive and is_stalled:
        status_icon = f'{RED}! STALLED{RESET} (>{stall_timeout//60}min 无输出)'
        stalled_count += 1
        running_count += 1
    elif is_alive:
        status_icon = f'{GREEN}● RUNNING{RESET}'
        running_count += 1
    else:
        if unread_count > 0:
            status_icon = f'{BLUE}✓ DONE{RESET}'
        else:
            status_icon = f'{YELLOW}○ STOPPED{RESET}'
        completed_count += 1

    # ── 显示 Agent 信息
    print(f'  {BOLD}[{role.upper()}]{RESET} {agent_id}')
    task_display = task_id[:40] + '...' if len(task_id) > 40 else task_id
    print(f'    状态: {status_icon}  |  任务: {task_display}')

    if is_stalled:
        print(f'    {RED}⚠️  Agent 疑似挂起！运行: ./scripts/agent-kill.sh {agent_id}{RESET}')

    if unread_count > 0:
        print(f'    {YELLOW}📬 {unread_count} 条未读消息:{RESET}')
        for msg in unread_messages:
            msg_type    = msg.get('type', 'unknown')
            payload     = msg.get('payload', {})
            summary     = payload.get('summary', payload.get('reason', ''))[:80]
            next_action = payload.get('next_action', '')
            print(f'      ▸ [{msg_type}] {summary}')
            if next_action:
                print(f'        → next_action: {CYAN}{next_action}{RESET}')
    else:
        print(f'    📭 无未读消息')
    print()

# ── 汇总
print(f'  {BOLD}─────────────────────────────────────────{RESET}')
stalled_info = f' | {RED}{stalled_count} STALLED{RESET}' if stalled_count > 0 else ''
print(f'  合计: {GREEN}{running_count} 运行中{RESET} | {BLUE}{completed_count} 已完成{RESET}{stalled_info} | {YELLOW if total_unread > 0 else RESET}{total_unread} 未读消息{RESET}')
print()
if total_unread > 0:
    print(f'  💡 使用 {CYAN}./scripts/agent-message.sh list-unread{RESET} 查看详情')
if stalled_count > 0:
    print(f'  ⚠️  有 {stalled_count} 个 Agent 疑似挂起，请检查日志后终止')
PYEOF
}

# ── 主逻辑 ────────────────────────────────────────────────────────────────
if [[ "$WATCH_MODE" == "true" ]]; then
    # 尝试使用 inotifywait（如果可用且在 Linux 原生 FS 上）
    ROUTING_DIR="$CA_QUEUE_ROUTING_DIR"
    if command -v inotifywait &>/dev/null && [[ "$ROUTING_DIR" == /tmp/* || "$ROUTING_DIR" == /home/* ]]; then
        echo "🔄 inotifywait 监控模式（文件变更时自动刷新，Ctrl+C 退出）..."
        run_monitor
        inotifywait -q -e modify,create -r "$ROUTING_DIR" --format '%w%f' 2>/dev/null \
        | while IFS= read -r changed_file; do
            if [[ "$changed_file" == *outbox.jsonl ]]; then
                run_monitor
            fi
        done
    else
        POLL_INTERVAL="${CA_MONITOR_POLL_SECONDS:-10}"
        echo "🔄 轮询监控模式（每 ${POLL_INTERVAL} 秒刷新，Ctrl+C 退出）..."
        while true; do
            run_monitor
            sleep "$POLL_INTERVAL"
        done
    fi
else
    run_monitor
fi
