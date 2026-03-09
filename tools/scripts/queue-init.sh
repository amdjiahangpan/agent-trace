#!/usr/bin/env bash
# queue-init.sh - 注册新任务到队列
# Usage: ./scripts/queue-init.sh --title "..." --role ROLE --project NAME
#        [--description "..."] [--acceptance-criteria "..."] [--depends-on TASK_ID]
# Output: TASK_ID (stdout)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/lib/config.sh"

LIB_DIR="$SCRIPT_DIR/lib"

# ── 参数解析 ────────────────────────────────────────────────────────────
TITLE=""
ROLE=""
PROJECT=""
DESCRIPTION=""
ACCEPTANCE_CRITERIA=""
DEPENDS_ON=""   # 逗号分隔的前置任务 ID 列表

while [[ $# -gt 0 ]]; do
    case "$1" in
        --title)               TITLE="$2";                shift 2 ;;
        --role)                ROLE="$2";                 shift 2 ;;
        --project)             PROJECT="$2";              shift 2 ;;
        --description)         DESCRIPTION="$2";          shift 2 ;;
        --acceptance-criteria) ACCEPTANCE_CRITERIA="$2";  shift 2 ;;
        --depends-on)          DEPENDS_ON="$2";           shift 2 ;;
        *) echo "❌ 未知参数: $1" >&2; exit 1 ;;
    esac
done

# ── 参数校验 ────────────────────────────────────────────────────────────
if [[ -z "$TITLE" ]]; then
    echo "❌ 缺少 --title 参数" >&2
    echo "Usage: $0 --title '任务标题' --role developer --project my-blog" >&2
    exit 1
fi

if [[ -z "$ROLE" ]]; then
    echo "❌ 缺少 --role 参数" >&2
    echo "可用角色: planner, developer, reviewer, tester, architect, devops" >&2
    exit 1
fi

# ── 生成任务 ID ──────────────────────────────────────────────────────────
TIMESTAMP="$(date -u +%Y%m%d-%H%M%S)"
RANDOM_SUFFIX="$(generate_id_suffix)"
TASK_ID="task-${TIMESTAMP}-${RANDOM_SUFFIX}"
CREATED_AT="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

# 确定初始状态（有前置依赖时为 blocked_by_dependency）
if [[ -n "$DEPENDS_ON" ]]; then
    INITIAL_STATUS="blocked_by_dependency"
else
    INITIAL_STATUS="pending"
fi

# ── 确保目录存在 ─────────────────────────────────────────────────────────
mkdir -p "$CA_QUEUE_INBOX_DIR" "$CA_REGISTRY_DIR"

# ── 写入任务 JSON（通过环境变量传递，防止注入）─────────────────────────
TASK_FILE="$CA_QUEUE_INBOX_DIR/${TASK_ID}.json"

CA_TASK_ID="$TASK_ID" CA_CREATED_AT="$CREATED_AT" CA_TITLE="$TITLE" \
CA_DESCRIPTION="$DESCRIPTION" CA_ROLE="$ROLE" CA_PROJECT="$PROJECT" \
CA_ACCEPTANCE="$ACCEPTANCE_CRITERIA" CA_TASK_FILE="$TASK_FILE" \
CA_DEPENDS_ON="$DEPENDS_ON" CA_STATUS="$INITIAL_STATUS" \
python3 - <<'PYEOF'
import json, os

depends_on_str = os.environ.get('CA_DEPENDS_ON', '')
depends_on = [d.strip() for d in depends_on_str.split(',') if d.strip()]

task = {
    'schema': 'task/v1',
    'task_id': os.environ['CA_TASK_ID'],
    'created_at': os.environ['CA_CREATED_AT'],
    'title': os.environ['CA_TITLE'],
    'description': os.environ['CA_DESCRIPTION'],
    'role_required': os.environ['CA_ROLE'],
    'context': {
        'project': os.environ['CA_PROJECT']
    },
    'acceptance_criteria': [c.strip() for c in os.environ['CA_ACCEPTANCE'].split(',') if c.strip()],
    'depends_on': depends_on,
    'status': os.environ['CA_STATUS']
}

with open(os.environ['CA_TASK_FILE'], 'w', encoding='utf-8') as f:
    json.dump(task, f, ensure_ascii=False, indent=2)
PYEOF

# 校验写入的任务 JSON
CA_VALIDATE_JSON="$(cat "$TASK_FILE")" \
python3 "$LIB_DIR/validate.py" task --json - >/dev/null

# ── 更新任务注册表（带 flock 锁）─────────────────────────────────────────
# 直接从已写好并校验过的任务文件提取，不重复构建
CA_TASK_JSON="$(
CA_TASK_FILE="$TASK_FILE" CA_STATUS="$INITIAL_STATUS" \
python3 - <<'PYEOF'
import json, os

with open(os.environ['CA_TASK_FILE'], 'r', encoding='utf-8') as f:
    task = json.load(f)

# 注册表记录仅保留摘要字段（完整数据在任务文件中）
print(json.dumps({
    'task_id':    task['task_id'],
    'title':      task['title'],
    'role':       task['role_required'],
    'project':    task.get('context', {}).get('project', ''),
    'status':     task['status'],
    'depends_on': task.get('depends_on', []),
    'created_at': task['created_at'],
    'agent_id':   None
}, ensure_ascii=False))
PYEOF
)"

CA_TASK_JSON="$CA_TASK_JSON" \
python3 "$LIB_DIR/registry.py" add-task \
    --registry "$CA_TASKS_REGISTRY" \
    --task-json -

# ── 输出 TASK_ID（供调用者捕获）─────────────────────────────────────────
echo "$TASK_ID"
