#!/usr/bin/env bash
# scripts/lib/config.sh - 所有脚本共享的配置变量
# Usage: source "$(dirname "${BASH_SOURCE[0]}")/lib/config.sh"
# 注意：此文件需要 SCRIPT_DIR 和 WORKSPACE_ROOT 已被调用脚本定义

# ── Worktree 路径 ─────────────────────────────────────────────────────────
# 在 WSL 中使用 /tmp（Linux 原生 FS），避免 NTFS 性能问题
CA_WORKTREES_BASE="${CA_WORKTREES_BASE:-/tmp/ca-worktrees}"

# ── Agent 系统根目录 ──────────────────────────────────────────────────────
CA_AGENTS_DIR="${WORKSPACE_ROOT}/system/agents"
CA_REGISTRY_DIR="${CA_AGENTS_DIR}/registry"
CA_AGENTS_REGISTRY="${CA_REGISTRY_DIR}/agents.json"
CA_TASKS_REGISTRY="${CA_REGISTRY_DIR}/tasks.json"
CA_QUEUE_INBOX_DIR="${CA_AGENTS_DIR}/queue/inbox"
CA_QUEUE_ROUTING_DIR="${CA_AGENTS_DIR}/queue/routing"
CA_LOGS_DIR="${CA_AGENTS_DIR}/logs"
CA_ROLES_DIR="${CA_AGENTS_DIR}/roles"

# ── Agent 超时配置 ────────────────────────────────────────────────────────
CA_STALL_TIMEOUT_SECONDS="${CA_STALL_TIMEOUT_SECONDS:-600}"  # 10 分钟无输出视为 STALLED

# ── 执行层配置（可替换 claude-code 为其他 Agent runner）────────────────────
# 支持的值：
#   claude-code  （默认）— 使用 claude --dangerously-skip-permissions --print
#   echo         — 仅打印命令，不执行（用于验证/调试）
#   <任意路径>   — 自定义 runner，接收 system-prompt 文件路径和用户消息作为参数
CA_AGENT_RUNNER="${CA_AGENT_RUNNER:-claude-code}"

# ── 工具函数 ──────────────────────────────────────────────────────────────

# 生成随机 ID 后缀（6 位十六进制）
generate_id_suffix() {
    python3 -c 'import os; print(os.urandom(3).hex())'
}

# 检查必要工具是否可用
check_required_tools() {
    local missing=()
    for tool in "$@"; do
        if ! command -v "$tool" &>/dev/null; then
            missing+=("$tool")
        fi
    done
    if [[ ${#missing[@]} -gt 0 ]]; then
        echo "❌ 缺少必要工具: ${missing[*]}" >&2
        return 1
    fi
}
