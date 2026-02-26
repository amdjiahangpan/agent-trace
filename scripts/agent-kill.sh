#!/usr/bin/env bash
# agent-kill.sh - 终止 Agent 并更新注册表
# Usage: ./scripts/agent-kill.sh AGENT_ID [--force]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/lib/config.sh"

LIB_DIR="$SCRIPT_DIR/lib"

AGENT_ID="${1:-}"
FORCE=false

if [[ -z "$AGENT_ID" ]]; then
    echo "❌ 缺少 AGENT_ID 参数" >&2
    echo "Usage: $0 AGENT_ID [--force]" >&2
    echo ""
    echo "运行中的 Agents:"
    if command -v tmux &>/dev/null; then
        tmux list-sessions 2>/dev/null | grep "^ca-" || echo "  (无 ca- 前缀的 session)"
    fi
    echo ""
    echo "提示: 使用 ./scripts/agent-monitor.sh 查看 Agent 列表"
    exit 1
fi

if [[ "${2:-}" == "--force" ]]; then
    FORCE=true
fi

SESSION_NAME="ca-${AGENT_ID}"

# ── 终止 tmux session ────────────────────────────────────────────────────
if command -v tmux &>/dev/null && tmux has-session -t "$SESSION_NAME" 2>/dev/null; then
    tmux kill-session -t "$SESSION_NAME"
    echo "✅ tmux session '$SESSION_NAME' 已终止"
else
    echo "ℹ️  tmux session '$SESSION_NAME' 不存在或已停止"
fi

# ── 更新 Agent 注册表（带 flock 锁）─────────────────────────────────────
if [[ -f "$CA_AGENTS_REGISTRY" ]]; then
    python3 "$LIB_DIR/registry.py" update-agent-status \
        --registry "$CA_AGENTS_REGISTRY" \
        --agent-id "$AGENT_ID" \
        --status "terminated" \
    && echo "✅ 注册表状态已更新为 terminated" \
    || echo "⚠️  注册表中未找到 Agent: $AGENT_ID"
fi

# ── 清理临时 worktree（仅 --force 时）───────────────────────────────────
if [[ "$FORCE" == "true" ]]; then
    WORKTREE_PATH="${CA_WORKTREES_BASE}/${AGENT_ID}"
    if [[ -d "$WORKTREE_PATH" ]]; then
        rm -rf "$WORKTREE_PATH"
        echo "✅ worktree 已清理: $WORKTREE_PATH"
    fi
fi

echo ""
echo "Agent '$AGENT_ID' 已终止"
echo "查看日志: cat $CA_LOGS_DIR/${AGENT_ID}/session.log"
