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

# 查找指定日期的 memory 文件
# memory/ 有两种布局：
#   1. 根目录：memory/YYYY-MM-DD.md（旧文件）
#   2. 周子目录：memory/YYYY-WNN/YYYY-MM-DD.md（archive-memory.sh 归档后）
# 优先返回根目录文件；若不存在则查 YYYY-WNN/ 子目录。
# 用法：find_memory_file <MEMORY_DIR> <YYYY-MM-DD>
# 返回：文件绝对路径（找到）或空字符串（未找到）
find_memory_file() {
    local mem_dir="$1"
    local datestr="$2"
    local root_file="$mem_dir/$datestr.md"
    if [ -f "$root_file" ]; then
        echo "$root_file"
        return
    fi
    local week
    week=$(date -d "$datestr" +%G-W%V 2>/dev/null) || return
    local week_file="$mem_dir/$week/$datestr.md"
    if [ -f "$week_file" ]; then
        echo "$week_file"
        return
    fi
    echo ""
}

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
