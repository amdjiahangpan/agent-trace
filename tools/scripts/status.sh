#!/usr/bin/env bash
# status.sh - 系统全局状态 Dashboard
# Usage: ./scripts/status.sh
# 一条命令了解整个 Claude Assistant 多 Agent 系统的状态

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/lib/config.sh"

CA_AGENTS_REGISTRY="$CA_AGENTS_REGISTRY" \
CA_TASKS_REGISTRY="$CA_TASKS_REGISTRY" \
CA_STALL_TIMEOUT_SECONDS="$CA_STALL_TIMEOUT_SECONDS" \
CA_SCRIPT_DIR="$SCRIPT_DIR" \
python3 - <<'PYEOF'
import json, os, sys, time
from datetime import datetime, timezone

# 引入共享库
script_dir = os.environ['CA_SCRIPT_DIR']
sys.path.insert(0, os.path.join(script_dir, 'lib'))
from agent_status import get_agent_status

# ── 颜色 ──────────────────────────────────────────────────────────────────
GREEN  = '\033[0;32m'
YELLOW = '\033[1;33m'
RED    = '\033[0;31m'
BLUE   = '\033[0;34m'
CYAN   = '\033[0;36m'
BOLD   = '\033[1m'
DIM    = '\033[2m'
RESET  = '\033[0m'

agents_registry = os.environ.get('CA_AGENTS_REGISTRY', '')
tasks_registry  = os.environ.get('CA_TASKS_REGISTRY', '')
stall_timeout   = int(os.environ.get('CA_STALL_TIMEOUT_SECONDS', '600'))

now = datetime.now(timezone.utc)

# ── 标题 ──────────────────────────────────────────────────────────────────
print(f'{BOLD}Claude Assistant Status — {now.strftime("%Y-%m-%d %H:%M:%S UTC")}{RESET}')
print('═' * 55)

# ── 加载数据 ──────────────────────────────────────────────────────────────
def load_json(path, default_key):
    if not path or not os.path.exists(path):
        return {default_key: []}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {default_key: []}

agents_data = load_json(agents_registry, 'agents')
tasks_data  = load_json(tasks_registry, 'tasks')

agents = agents_data.get('agents', [])
tasks  = tasks_data.get('tasks', [])

# ── 任务统计 ──────────────────────────────────────────────────────────────
task_counts = {'pending': 0, 'assigned': 0, 'done': 0, 'blocked_by_dependency': 0, 'other': 0}
for t in tasks:
    status = t.get('status', 'pending')
    if status in task_counts:
        task_counts[status] += 1
    elif status in ('in_progress',):
        task_counts['assigned'] += 1
    else:
        task_counts['other'] += 1

print(f'\n{BOLD}TASKS{RESET}    '
      f'pending:{YELLOW}{task_counts["pending"]}{RESET}  '
      f'assigned:{CYAN}{task_counts["assigned"]}{RESET}  '
      f'done:{GREEN}{task_counts["done"]}{RESET}  '
      f'blocked:{DIM}{task_counts["blocked_by_dependency"]}{RESET}')

# ── Agent 统计 ────────────────────────────────────────────────────────────
agent_running   = 0
agent_done      = 0
agent_stalled   = 0
total_unread    = 0
agent_details   = []

for agent in agents:
    agent_id = agent['agent_id']
    role     = agent.get('role', '?')

    st = get_agent_status(agent, stall_timeout)
    is_alive     = st['is_alive']
    is_stalled   = st['is_stalled']
    unread_count = st['unread_count']
    unread_msgs  = st['unread_msgs']
    total_unread += unread_count

    # 计时
    created_at_str = agent.get('created_at', '')
    elapsed = ''
    if created_at_str:
        try:
            created_dt = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
            secs = int((now - created_dt).total_seconds())
            elapsed = f'{secs//60}m' if secs < 3600 else f'{secs//3600}h{(secs%3600)//60}m'
        except ValueError:
            pass

    agent_details.append({
        'agent_id':   agent_id,
        'role':       role,
        'is_alive':   is_alive,
        'is_stalled': is_stalled,
        'unread':     unread_count,
        'unread_msgs': unread_msgs,
        'elapsed':    elapsed,
    })

    if is_alive:
        agent_running += 1
    else:
        agent_done += 1
    if is_stalled:
        agent_stalled += 1

stalled_str = f'  {RED}stalled:{agent_stalled}{RESET}' if agent_stalled > 0 else ''
print(f'{BOLD}AGENTS{RESET}   '
      f'running:{GREEN}{agent_running}{RESET}  '
      f'done:{BLUE}{agent_done}{RESET}  '
      f'stalled:{RED}{agent_stalled}{RESET}')

unread_color = YELLOW if total_unread > 0 else DIM
print(f'{BOLD}MESSAGES{RESET} unread:{unread_color}{total_unread}{RESET}')

# ── 活动 Agent 详情 ───────────────────────────────────────────────────────
active = [a for a in agent_details if a['is_alive'] or a['unread'] > 0]
if active:
    print(f'\n{BOLD}Active Agents:{RESET}')
    for a in active:
        role_tag = f'[{a["role"].upper()}]'
        elapsed  = f'({a["elapsed"]})' if a['elapsed'] else ''

        if a['is_stalled']:
            status_str = f'{RED}! STALLED{RESET}'
        elif a['is_alive']:
            status_str = f'{GREEN}RUNNING{RESET}'
        else:
            status_str = f'{BLUE}DONE{RESET}'

        unread_note = ''
        if a['unread'] > 0:
            # 获取最后一条未读消息的 next_action
            last_msg  = a['unread_msgs'][-1]
            next_act  = last_msg.get('payload', {}).get('next_action', '')
            unread_note = f'  {YELLOW}{a["unread"]} unread{RESET}'
            if next_act:
                unread_note += f' ← {CYAN}{next_act}{RESET}'

        print(f'  {CYAN}{role_tag:<12}{RESET} {a["agent_id"]:<35} {status_str:<20} {elapsed}{unread_note}')

# ── 待分配任务 ────────────────────────────────────────────────────────────
pending_tasks = [t for t in tasks if t.get('status') == 'pending']
if pending_tasks:
    print(f'\n{BOLD}Pending Tasks (unassigned):{RESET}')
    for t in pending_tasks[:5]:  # 最多显示 5 条
        role = t.get('role', '?')
        print(f'  {DIM}{t["task_id"][:24]}{RESET}  "{t.get("title","?")}"  [{role}]')
    if len(pending_tasks) > 5:
        print(f'  ... 共 {len(pending_tasks)} 条待分配任务')

# ── 近期事件（outbox 最新消息）────────────────────────────────────────────
from messages import read_messages as _read_messages
print(f'\n{BOLD}Recent Events:{RESET}')
events = []
for agent in agents:
    outbox_file = agent.get('outbox_file', '')
    if not outbox_file:
        continue
    for msg in _read_messages(outbox_file):
        events.append((msg.get('timestamp', ''), agent['agent_id'], msg))

events.sort(key=lambda x: x[0], reverse=True)
if events:
    for ts, agent_id, msg in events[:5]:
        time_str = ts[11:16] if len(ts) >= 16 else ts
        msg_type = msg.get('type', '?')
        next_act = msg.get('payload', {}).get('next_action', '')
        next_str = f' → {next_act}' if next_act else ''
        print(f'  {DIM}{time_str}{RESET}  {agent_id}  {msg_type}{next_str}')
else:
    print(f'  {DIM}暂无事件记录{RESET}')

# ── 操作提示 ──────────────────────────────────────────────────────────────
print()
if total_unread > 0:
    print(f'  💡 {CYAN}./scripts/agent-message.sh list-unread{RESET}   查看未读消息')
if agent_stalled > 0:
    print(f'  ⚠️  {RED}./scripts/agent-kill.sh AGENT_ID{RESET}         终止挂起 Agent')
if not agents:
    print(f'  🚀 {CYAN}./scripts/status.sh{RESET} → 运行后查看完整状态')
    print('  📋 TASK_ID=$(./scripts/queue-init.sh --title "..." --role developer --project app)')
    print('     AGENT_ID=$(./scripts/agent-spawn.sh --role developer --task-id $TASK_ID)')
PYEOF
