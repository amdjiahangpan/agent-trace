#!/usr/bin/env bash
# agent-message.sh - 读写 Agent 消息队列
# Usage:
#   ./scripts/agent-message.sh list-unread
#   ./scripts/agent-message.sh read --agent AGENT_ID
#   ./scripts/agent-message.sh write --to AGENT_ID --type TYPE [--payload-json '{...}'] [--task-id TASK_ID]
#   ./scripts/agent-message.sh mark-read --agent AGENT_ID

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/lib/config.sh"

LIB_DIR="$SCRIPT_DIR/lib"

# ── 颜色定义 ────────────────────────────────────────────────────────────
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
GREEN='\033[0;32m'
BOLD='\033[1m'
RESET='\033[0m'

# ── 子命令 ────────────────────────────────────────────────────────────────
SUBCOMMAND="${1:-}"

case "$SUBCOMMAND" in

# ── list-unread: 扫描所有 agent outbox ─────────────────────────────────
list-unread)
    if [[ ! -f "$CA_AGENTS_REGISTRY" ]]; then
        echo "📭 暂无 Agent 注册记录"
        exit 0
    fi

    CA_AGENTS_REGISTRY="$CA_AGENTS_REGISTRY" \
    python3 - <<'PYEOF'
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__) if '__file__' in dir() else '.', ''))

agents_file = os.environ['CA_AGENTS_REGISTRY']
with open(agents_file, 'r', encoding='utf-8') as f:
    registry = json.load(f)

agents = registry.get('agents', [])
total_unread = 0

for agent in agents:
    agent_id = agent['agent_id']
    outbox_file = agent.get('outbox_file', '')
    if not outbox_file or not os.path.exists(outbox_file):
        continue

    unread = []
    with open(outbox_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
                if not msg.get('read', True):
                    unread.append(msg)
            except json.JSONDecodeError:
                pass

    if unread:
        print(f'Agent: {agent_id} ({agent.get("role","?")})')
        for msg in unread:
            print(f'  msg_id:  {msg.get("msg_id","?")}')
            print(f'  type:    {msg.get("type","?")}')
            payload = msg.get('payload', {})
            if 'summary' in payload:
                print(f'  summary: {payload["summary"]}')
            if 'next_action' in payload:
                print(f'  next:    {payload["next_action"]}')
            if 'reason' in payload:
                print(f'  reason:  {payload["reason"]}')
            if 'question' in payload:
                print(f'  question:{payload["question"]}')
            print()
        total_unread += len(unread)

if total_unread == 0:
    print('📭 暂无未读消息')
else:
    print(f'合计 {total_unread} 条未读消息')
PYEOF
    ;;

# ── read: 显示指定 agent 的所有 outbox 消息 ─────────────────────────────
read)
    AGENT_ID=""
    shift
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --agent) AGENT_ID="$2"; shift 2 ;;
            *) echo "❌ 未知参数: $1" >&2; exit 1 ;;
        esac
    done

    if [[ -z "$AGENT_ID" ]]; then
        echo "❌ 缺少 --agent 参数" >&2
        exit 1
    fi

    OUTBOX_FILE="$CA_QUEUE_ROUTING_DIR/${AGENT_ID}/outbox.jsonl"
    if [[ ! -f "$OUTBOX_FILE" ]]; then
        echo "❌ outbox 文件不存在: $OUTBOX_FILE" >&2
        echo "   Agent 是否已启动？运行: ./scripts/agent-monitor.sh" >&2
        exit 1
    fi

    CA_OUTBOX_FILE="$OUTBOX_FILE" python3 - <<'PYEOF'
import json, os

with open(os.environ['CA_OUTBOX_FILE'], 'r', encoding='utf-8') as f:
    lines = [l.strip() for l in f if l.strip()]

if not lines:
    print('📭 outbox 为空')
else:
    for i, line in enumerate(lines):
        try:
            msg = json.loads(line)
            read_status = '✓ 已读' if msg.get('read') else '● 未读'
            print(f'[{i+1}] {read_status} | {msg.get("type","?")} | {msg.get("timestamp","?")}')
            payload = msg.get('payload', {})
            for k, v in payload.items():
                if isinstance(v, list):
                    print(f'  {k}: {v}')
                else:
                    print(f'  {k}: {str(v)[:100]}')
            print()
        except json.JSONDecodeError:
            print(f'[{i+1}] ❌ 无效 JSON: {line[:80]}')
PYEOF
    ;;

# ── write: 向 agent inbox 追加消息（修复 Shell 注入）───────────────────
write)
    TO_AGENT=""
    MSG_TYPE=""
    PAYLOAD_JSON="{}"
    TASK_ID=""
    shift
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --to)           TO_AGENT="$2";      shift 2 ;;
            --type)         MSG_TYPE="$2";      shift 2 ;;
            --payload-json) PAYLOAD_JSON="$2";  shift 2 ;;
            --task-id)      TASK_ID="$2";       shift 2 ;;
            *) echo "❌ 未知参数: $1" >&2; exit 1 ;;
        esac
    done

    if [[ -z "$TO_AGENT" || -z "$MSG_TYPE" ]]; then
        echo "❌ 缺少必要参数" >&2
        echo "Usage: $0 write --to AGENT_ID --type TYPE [--payload-json '{...}'] [--task-id TASK_ID]" >&2
        exit 1
    fi

    INBOX_FILE="$CA_QUEUE_ROUTING_DIR/${TO_AGENT}/inbox.jsonl"
    if [[ ! -f "$INBOX_FILE" ]]; then
        echo "❌ inbox 文件不存在，Agent 是否已启动？" >&2
        echo "   路径: $INBOX_FILE" >&2
        echo "   运行: AGENT_ID=\$(./scripts/agent-spawn.sh --role ROLE --task-id TASK_ID)" >&2
        exit 1
    fi

    # 先构建完整消息，再校验，校验失败则退出（不写入）
    MSG_TIMESTAMP="$(date -u +%Y%m%dT%H%M%S)"
    CA_INBOX_FILE="$INBOX_FILE" CA_TO_AGENT="$TO_AGENT" CA_MSG_TYPE="$MSG_TYPE" \
    CA_TASK_ID="$TASK_ID" CA_MSG_TIMESTAMP="$MSG_TIMESTAMP" CA_PAYLOAD_JSON="$PAYLOAD_JSON" \
    python3 - <<'PYEOF'
import json, os, sys

# 所有变量通过环境变量传入（防止 Shell 注入）
inbox_file    = os.environ['CA_INBOX_FILE']
to_agent      = os.environ['CA_TO_AGENT']
msg_type      = os.environ['CA_MSG_TYPE']
task_id       = os.environ.get('CA_TASK_ID', '')
msg_timestamp = os.environ['CA_MSG_TIMESTAMP']
payload_str   = os.environ.get('CA_PAYLOAD_JSON', '{}')

msg_random = os.urandom(3).hex()
msg_id     = f'msg-{msg_timestamp}-{msg_random}'

try:
    payload = json.loads(payload_str) if payload_str.strip() else {}
except json.JSONDecodeError as e:
    print(f'❌ payload JSON 解析失败: {e}', file=sys.stderr)
    sys.exit(1)

from datetime import datetime, timezone
timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

msg = {
    'schema': 'message/v1',
    'msg_id': msg_id,
    'timestamp': timestamp,
    'from': 'orchestrator',
    'to': to_agent,
    'task_id': task_id,
    'type': msg_type,
    'payload': payload,
    'read': False
}

# Schema 校验在写入前执行，失败则退出（不写入任何内容）
VALID_MESSAGE_TYPES = {
    'task_assignment', 'task_complete', 'blocked',
    'progress_update', 'needs_input', 'feedback',
}
if msg_type not in VALID_MESSAGE_TYPES:
    print(f'❌ 非法 message type: {msg_type!r}', file=sys.stderr)
    print(f'   合法值: {sorted(VALID_MESSAGE_TYPES)}', file=sys.stderr)
    sys.exit(1)

with open(inbox_file, 'a', encoding='utf-8') as f:
    f.write(json.dumps(msg, ensure_ascii=False) + '\n')

print(f'✅ 消息已写入 {inbox_file}')
print(f'   msg_id: {msg_id}')
print(f'   type: {msg_type}')
PYEOF
    ;;

# ── mark-read: 标记 agent outbox 消息为已读 ──────────────────────────────
mark-read)
    AGENT_ID=""
    shift
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --agent) AGENT_ID="$2"; shift 2 ;;
            *) echo "❌ 未知参数: $1" >&2; exit 1 ;;
        esac
    done

    if [[ -z "$AGENT_ID" ]]; then
        echo "❌ 缺少 --agent 参数" >&2
        exit 1
    fi

    OUTBOX_FILE="$CA_QUEUE_ROUTING_DIR/${AGENT_ID}/outbox.jsonl"
    if [[ ! -f "$OUTBOX_FILE" ]]; then
        echo "❌ outbox 文件不存在: $OUTBOX_FILE" >&2
        exit 1
    fi

    python3 "$LIB_DIR/messages.py" mark-read --file "$OUTBOX_FILE"
    ;;

# ── 帮助 ────────────────────────────────────────────────────────────────
*)
    echo "Usage: $0 <subcommand> [options]"
    echo ""
    echo "Subcommands:"
    echo "  list-unread                          扫描所有 agent，显示未读消息"
    echo "  read --agent AGENT_ID                显示指定 agent 的 outbox"
    echo "  write --to AGENT_ID --type TYPE      向 agent inbox 写入消息"
    echo "        [--payload-json '{...}']"
    echo "        [--task-id TASK_ID]"
    echo "  mark-read --agent AGENT_ID           标记 outbox 消息为已读"
    echo ""
    echo "合法 message type: task_assignment, task_complete, blocked,"
    echo "                   progress_update, needs_input, feedback"
    exit 1
    ;;

esac
