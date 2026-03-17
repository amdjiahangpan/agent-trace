#!/bin/bash
# env-signal-scan.sh — 扫描最近 7 天 memory/*.md 中的 [env-signal] 行
# 新条目追加到 PLAYBOOK.instance.md，无新条目完全静默
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MEMORY_DIR="${MEMORY_DIR:-$(cd "$SCRIPT_DIR/../../memory" && pwd)}"
PLAYBOOK_INSTANCE="${PLAYBOOK_INSTANCE:-$(cd "$SCRIPT_DIR/../../system/soul" && pwd)/PLAYBOOK.instance.md}"

[ -d "$MEMORY_DIR" ] || { echo "ERROR: MEMORY_DIR '$MEMORY_DIR' 不存在" >&2; exit 1; }

new_count=0

for i in $(seq 0 6); do
  filedate=$(date -d "$i days ago" +%Y-%m-%d)
  memfile="$MEMORY_DIR/$filedate.md"
  [ -f "$memfile" ] || continue

  while IFS= read -r line; do
    if [[ "$line" == *"[env-signal]"* ]]; then
      if ! grep -qF -- "$line" "$PLAYBOOK_INSTANCE" 2>/dev/null; then
        echo "$line" >> "$PLAYBOOK_INSTANCE"
        new_count=$((new_count+1))
      fi
    fi
  done < "$memfile"
done

if [ "$new_count" -gt 0 ]; then
  echo "新增 $new_count 条"
fi
