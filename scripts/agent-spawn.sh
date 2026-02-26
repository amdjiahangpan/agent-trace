#!/usr/bin/env bash
# agent-spawn.sh - 生成后台 Agent
# Usage: ./scripts/agent-spawn.sh --role ROLE --task-id TASK_ID [--worktree]
# Output: AGENT_ID (stdout)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/lib/config.sh"

LIB_DIR="$SCRIPT_DIR/lib"

# ── 参数解析 ────────────────────────────────────────────────────────────
ROLE=""
TASK_ID=""
USE_WORKTREE=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --role)     ROLE="$2";      shift 2 ;;
        --task-id)  TASK_ID="$2";   shift 2 ;;
        --worktree) USE_WORKTREE=true; shift ;;
        *) echo "❌ 未知参数: $1" >&2; exit 1 ;;
    esac
done

# ── 参数校验 ────────────────────────────────────────────────────────────
if [[ -z "$ROLE" || -z "$TASK_ID" ]]; then
    echo "❌ 缺少必要参数" >&2
    echo "Usage: $0 --role developer --task-id task-20260226-143022-a1b2c3 [--worktree]" >&2
    exit 1
fi

# 检查 role 文件存在
ROLE_FILE="$CA_ROLES_DIR/${ROLE}.md"
if [[ ! -f "$ROLE_FILE" ]]; then
    echo "❌ 角色文件不存在: $ROLE_FILE" >&2
    available=$(ls "$CA_ROLES_DIR/" 2>/dev/null | grep -v '_template' | sed 's/\.md//' | tr '\n' ' ')
    echo "   可用角色: $available" >&2
    exit 1
fi

# 检查任务文件存在
TASK_FILE="$CA_QUEUE_INBOX_DIR/${TASK_ID}.json"
if [[ ! -f "$TASK_FILE" ]]; then
    echo "❌ 任务文件不存在: $TASK_FILE" >&2
    echo "   请先创建任务: TASK_ID=\$(./scripts/queue-init.sh --title '...' --role $ROLE --project myapp)" >&2
    exit 1
fi

# 检查工具可用性
check_required_tools tmux claude python3

# ── 生成 Agent ID ────────────────────────────────────────────────────────
RANDOM_SUFFIX="$(generate_id_suffix)"
AGENT_ID="agent-${ROLE}-${RANDOM_SUFFIX}"
CREATED_AT="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
SESSION_NAME="ca-${AGENT_ID}"

# ── 创建 Agent 通信目录 ──────────────────────────────────────────────────
ROUTING_DIR="$CA_QUEUE_ROUTING_DIR/${AGENT_ID}"
INBOX_FILE="$ROUTING_DIR/inbox.jsonl"
OUTBOX_FILE="$ROUTING_DIR/outbox.jsonl"
LOG_DIR="$CA_LOGS_DIR/${AGENT_ID}"
LOG_FILE="$LOG_DIR/session.log"

mkdir -p "$ROUTING_DIR" "$LOG_DIR"
touch "$INBOX_FILE" "$OUTBOX_FILE"

# ── 处理 worktree 路径 ────────────────────────────────────────────────────
WORKTREE_PATH=""
if [[ "$USE_WORKTREE" == "true" ]]; then
    WORKTREE_PATH="${CA_WORKTREES_BASE}/${AGENT_ID}"
    mkdir -p "$WORKTREE_PATH"
fi

# ── 从任务文件提取信息，写入 Agent inbox ─────────────────────────────────
MSG_TIMESTAMP="$(date -u +%Y%m%dT%H%M%S)"
MSG_RANDOM="$(generate_id_suffix)"
MSG_ID="msg-${MSG_TIMESTAMP}-${MSG_RANDOM}"

# 通过环境变量传递，避免引号注入
CA_TASK_FILE="$TASK_FILE" CA_MSG_ID="$MSG_ID" CA_CREATED_AT="$CREATED_AT" \
CA_AGENT_ID="$AGENT_ID" CA_TASK_ID="$TASK_ID" CA_ROLE="$ROLE" \
CA_WORKTREE_PATH="$WORKTREE_PATH" CA_INBOX_FILE="$INBOX_FILE" \
python3 - <<'PYEOF'
import json, os

with open(os.environ['CA_TASK_FILE'], 'r', encoding='utf-8') as f:
    task = json.load(f)

worktree = os.environ['CA_WORKTREE_PATH'] or None

msg = {
    'schema': 'message/v1',
    'msg_id': os.environ['CA_MSG_ID'],
    'timestamp': os.environ['CA_CREATED_AT'],
    'from': 'orchestrator',
    'to': os.environ['CA_AGENT_ID'],
    'task_id': os.environ['CA_TASK_ID'],
    'type': 'task_assignment',
    'payload': {
        'role': os.environ['CA_ROLE'],
        'worktree_path': worktree,
        'instructions': task.get('description', ''),
        'title': task.get('title', ''),
        'acceptance_criteria': task.get('acceptance_criteria', []),
        'context': task.get('context', {}),
        'depends_on': task.get('depends_on', [])
    },
    'read': False
}

with open(os.environ['CA_INBOX_FILE'], 'a', encoding='utf-8') as f:
    f.write(json.dumps(msg, ensure_ascii=False) + '\n')
PYEOF

# ── 构建 system prompt（sed 替换 role 模板变量）────────────────────────────
SYSTEM_PROMPT_FILE="/tmp/ca-system-prompt-${AGENT_ID}.md"

sed \
    -e "s|{AGENT_ID}|${AGENT_ID}|g" \
    -e "s|{TASK_ID}|${TASK_ID}|g" \
    -e "s|{INBOX_FILE}|${INBOX_FILE}|g" \
    -e "s|{OUTBOX_FILE}|${OUTBOX_FILE}|g" \
    -e "s|{WORKTREE_PATH}|${WORKTREE_PATH:-${WORKSPACE_ROOT}}|g" \
    -e "s|{ROLE_NAME}|${ROLE}|g" \
    "$ROLE_FILE" > "$SYSTEM_PROMPT_FILE"

# ── 提取系统提示的 body（跳过 YAML frontmatter）──────────────────────────
SYSTEM_PROMPT_BODY_FILE="/tmp/ca-prompt-body-${AGENT_ID}.md"
CA_SYSTEM_PROMPT_FILE="$SYSTEM_PROMPT_FILE" CA_SYSTEM_PROMPT_BODY_FILE="$SYSTEM_PROMPT_BODY_FILE" \
python3 - <<'PYEOF'
import os

with open(os.environ['CA_SYSTEM_PROMPT_FILE'], 'r') as f:
    content = f.read()

# 跳过 YAML frontmatter (--- ... ---)
lines = content.split('\n')
if lines[0].strip() == '---':
    end_idx = 1
    while end_idx < len(lines) and lines[end_idx].strip() != '---':
        end_idx += 1
    body = '\n'.join(lines[end_idx+1:])
else:
    body = content

with open(os.environ['CA_SYSTEM_PROMPT_BODY_FILE'], 'w') as f:
    f.write(body.strip())
PYEOF

# ── 启动 tmux 会话 ────────────────────────────────────────────────────────
# 根据 CA_AGENT_RUNNER 构建执行命令（支持替换执行层）
USER_MSG="Read your inbox at $INBOX_FILE and begin executing the task assignment. After completing, write your result to $OUTBOX_FILE"

case "$CA_AGENT_RUNNER" in
    claude-code)
        # 默认：使用 claude --print（unset CLAUDECODE 绕过嵌套 session 检测）
        CLAUDE_CMD="unset CLAUDECODE; claude --dangerously-skip-permissions --print --system-prompt \"\$(cat '$SYSTEM_PROMPT_BODY_FILE')\" '$USER_MSG' 2>&1 | tee -a '$LOG_FILE'"
        ;;
    echo)
        # 调试模式：仅打印命令，不实际执行
        CLAUDE_CMD="echo '[DRY-RUN] CA_AGENT_RUNNER=echo'; echo 'system-prompt: $SYSTEM_PROMPT_BODY_FILE'; echo 'user-msg: $USER_MSG' | tee -a '$LOG_FILE'"
        ;;
    *)
        # 自定义 runner：传入 system-prompt 文件路径和用户消息
        CLAUDE_CMD="$CA_AGENT_RUNNER --system-prompt-file '$SYSTEM_PROMPT_BODY_FILE' --message '$USER_MSG' 2>&1 | tee -a '$LOG_FILE'"
        ;;
esac

# 创建 tmux 会话（后台运行）
tmux new-session -d -s "$SESSION_NAME" bash -c "$CLAUDE_CMD; echo '--- Agent session ended ---' >> '$LOG_FILE'"

# 清理临时文件（延迟，等 claude 读取后）
( sleep 30 && rm -f "$SYSTEM_PROMPT_FILE" "$SYSTEM_PROMPT_BODY_FILE" ) &

# ── 更新 Agent 注册表（带 flock 锁）─────────────────────────────────────
mkdir -p "$CA_REGISTRY_DIR"

CA_AGENT_JSON="$(
CA_AGENT_ID="$AGENT_ID" CA_ROLE="$ROLE" CA_TASK_ID="$TASK_ID" \
CA_SESSION_NAME="$SESSION_NAME" CA_INBOX_FILE="$INBOX_FILE" \
CA_OUTBOX_FILE="$OUTBOX_FILE" CA_LOG_FILE="$LOG_FILE" \
CA_WORKTREE_PATH="$WORKTREE_PATH" CA_CREATED_AT="$CREATED_AT" \
python3 - <<'PYEOF'
import json, os
print(json.dumps({
    'agent_id':     os.environ['CA_AGENT_ID'],
    'role':         os.environ['CA_ROLE'],
    'task_id':      os.environ['CA_TASK_ID'],
    'session_name': os.environ['CA_SESSION_NAME'],
    'status':       'running',
    'inbox_file':   os.environ['CA_INBOX_FILE'],
    'outbox_file':  os.environ['CA_OUTBOX_FILE'],
    'log_file':     os.environ['CA_LOG_FILE'],
    'worktree_path': os.environ['CA_WORKTREE_PATH'] or None,
    'created_at':   os.environ['CA_CREATED_AT']
}, ensure_ascii=False))
PYEOF
)"

CA_AGENT_JSON="$CA_AGENT_JSON" \
python3 "$LIB_DIR/registry.py" add-agent \
    --registry "$CA_AGENTS_REGISTRY" \
    --agent-json -

# 更新任务注册表中的 agent_id（带锁）
if [[ -f "$CA_TASKS_REGISTRY" ]]; then
    python3 "$LIB_DIR/registry.py" assign-task \
        --registry "$CA_TASKS_REGISTRY" \
        --task-id "$TASK_ID" \
        --agent-id "$AGENT_ID"
fi

# ── 输出 AGENT_ID ─────────────────────────────────────────────────────────
echo "$AGENT_ID"
