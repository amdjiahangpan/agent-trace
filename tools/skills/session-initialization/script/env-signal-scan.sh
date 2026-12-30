#!/bin/bash
# env-signal-scan.sh — 列出最近 7 天日志里还没写进 PLAYBOOK.instance.md 的 [env-signal]
# 由 session-init.sh 调用，结果进报告；agent 整理成条目后运行 --commit，之后不再列出。
# 用法：bash env-signal-scan.sh [--commit]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="${WORKSPACE_ROOT:-$(cd "$SCRIPT_DIR/../../../../.." && pwd)}"
source "$SCRIPT_DIR/../../../scripts/lib/config.sh"
MEMORY_DIR="${MEMORY_DIR:-$(cd "$SCRIPT_DIR/../../../../memory" && pwd)}"
# 每行一条「信号内容的 SHA256  原文」，删掉某行就会重新列出
PROCESSED_LOG="${PROCESSED_LOG:-$(cd "$SCRIPT_DIR/../../../../system" && pwd)/.env-signals-processed}"
touch "$PROCESSED_LOG"

for i in {0..6}; do
  file=$(find_memory_file "$MEMORY_DIR" "$(date -d "$i days ago" +%F)")
  [ -n "$file" ] || continue
  while IFS= read -r line; do
    hash=$(sha256sum <<< "$line" | cut -d' ' -f1)
    grep -qF "$hash" "$PROCESSED_LOG" && continue
    if [ "${1:-}" = "--commit" ]; then
      echo "$hash  $line" >> "$PROCESSED_LOG"
    else
      echo "- $(basename "$file" .md)：$line"
    fi
  done < <(grep -F '<!-- [env-signal]' "$file" || true)
done
