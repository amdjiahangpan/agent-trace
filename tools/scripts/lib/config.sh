#!/usr/bin/env bash
# scripts/lib/config.sh - 所有脚本共享的配置变量
# Usage: source "$(dirname "${BASH_SOURCE[0]}")/lib/config.sh"
# 注意：此文件需要 SCRIPT_DIR 和 WORKSPACE_ROOT 已被调用脚本定义

# ── Worktree 路径 ─────────────────────────────────────────────────────────
# 在 WSL 中使用 /tmp（Linux 原生 FS），避免 NTFS 性能问题
CA_WORKTREES_BASE="${CA_WORKTREES_BASE:-/tmp/ca-worktrees}"

# ── Agent 系统根目录 ──────────────────────────────────────────────────────
CA_AGENTS_DIR="${WORKSPACE_ROOT}/system/agents"
CA_LOGS_DIR="${CA_AGENTS_DIR}/logs"
CA_ROLES_DIR="${CA_AGENTS_DIR}/roles"

# ── Harness 路径 ───────────────────────────────────────────────────────────
CA_HARNESS_SCRIPTS_DIR="${WORKSPACE_ROOT}/tools/scripts"
CA_SKILLS_DIR="${WORKSPACE_ROOT}/tools/skills"
CA_PLANS_ACTIVE_DIR="${WORKSPACE_ROOT}/tasks/plans/active"
CA_PLANS_COMPLETED_DIR="${WORKSPACE_ROOT}/tasks/plans/completed"
CA_INDEX_FILE="${WORKSPACE_ROOT}/system/INDEX.md"

# ── 工具函数 ──────────────────────────────────────────────────────────────

# 某天日志的标准位置：memory/YYYY/YYYY-QN/YYYY-WNN/YYYY-MM-DD.md
# 年、季按日期算，周是 ISO 周。跨季、跨年的那一周在两边各有一个目录，
# 例如 2027-01-01 属于 2026-W53，放在 2027/2027-Q1/2026-W53/。
# 用法：memory_path <MEMORY_DIR> <YYYY-MM-DD>；日期无效时返回非 0
memory_path() {
    local year="${2:0:4}" month="${2:5:2}" week
    week=$(date -d "$2" +%G-W%V 2>/dev/null) || return 1
    echo "$1/$year/$year-Q$(( (10#$month + 2) / 3 ))/$week/$2.md"
}

# 查找指定日期的 memory 文件：先看标准位置，再看 memory/ 根目录（尚未归档的）
# 用法：find_memory_file <MEMORY_DIR> <YYYY-MM-DD>
# 返回：文件绝对路径（找到）或空字符串（未找到）
find_memory_file() {
    local file
    file=$(memory_path "$1" "$2") || return
    [ -f "$file" ] || file="$1/$2.md"
    [ -f "$file" ] || file=""
    echo "$file"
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
