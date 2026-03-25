#!/bin/bash
# env-signal-scan.sh — 扫描最近 7 天 memory/*.md 中的 [env-signal] 行
# 新条目追加到 PLAYBOOK.instance.md，无新条目完全静默
#
# 去重机制：维护独立的已处理信号日志 system/.env-signals-processed
# （记录信号内容的 SHA256 hash），与 PLAYBOOK.instance.md 格式无关，
# compact 后不会导致重复追加。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../../scripts/lib/config.sh"
MEMORY_DIR="${MEMORY_DIR:-$(cd "$SCRIPT_DIR/../../../../memory" && pwd)}"
PLAYBOOK_INSTANCE="${PLAYBOOK_INSTANCE:-$(cd "$SCRIPT_DIR/../../../../system/soul" && pwd)/PLAYBOOK.instance.md}"
PROCESSED_LOG="${PROCESSED_LOG:-$(cd "$SCRIPT_DIR/../../../../system" && pwd)/.env-signals-processed}"

[ -d "$MEMORY_DIR" ] || { echo "ERROR: MEMORY_DIR '$MEMORY_DIR' 不存在" >&2; exit 1; }

# 确保已处理日志存在
touch "$PROCESSED_LOG"

new_count=0

for i in $(seq 0 6); do
  filedate=$(date -d "$i days ago" +%Y-%m-%d)
  memfile=$(find_memory_file "$MEMORY_DIR" "$filedate")
  [ -n "$memfile" ] || continue

  while IFS= read -r line; do
    if [[ "$line" == *"[env-signal]"* ]]; then
      # 用信号内容的 SHA256 hash 做去重（与 PLAYBOOK.instance.md 格式无关）
      sig_hash=$(echo "$line" | sha256sum | cut -d' ' -f1)
      if ! grep -qF "$sig_hash" "$PROCESSED_LOG" 2>/dev/null; then
        echo "$line" >> "$PLAYBOOK_INSTANCE"
        echo "$sig_hash  $line" >> "$PROCESSED_LOG"
        new_count=$((new_count+1))
      fi
    fi
  done < "$memfile"
done

if [ "$new_count" -gt 0 ]; then
  echo "新增 $new_count 条"
fi
