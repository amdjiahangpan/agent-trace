#!/usr/bin/env bash
set -euo pipefail

# Personal Assistant Workspace - Backup Script
# 备份工作区（包含个人数据）
# Usage: ./scripts/backup.sh [BACKUP_DIR]

BACKUP_DIR="${1:-$HOME/backups/assistant}"
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
BACKUP_PATH="$BACKUP_DIR/assistant-$TIMESTAMP"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

echo "💾 Personal Assistant Workspace - 备份"
echo "工作区: $WORKSPACE_ROOT"
echo "备份到: $BACKUP_PATH"
echo ""

# 创建备份目录
mkdir -p "$BACKUP_DIR"

# 执行备份（排除 .git, node_modules, everything-claude-code）
echo "📦 正在备份..."
rsync -av \
  --exclude='.git' \
  --exclude='node_modules' \
  --exclude='everything-claude-code' \
  --exclude='*.tmp' \
  --exclude='*.log' \
  --exclude='.DS_Store' \
  "$WORKSPACE_ROOT/" "$BACKUP_PATH/"

echo ""
echo "✅ 备份完成！"
echo ""
echo "备份位置: $BACKUP_PATH"
echo "备份大小: $(du -sh "$BACKUP_PATH" | cut -f1)"
echo ""
echo "📋 备份内容包含："
echo "  - projects/  (项目管理文档)"
echo "  - notes/     (个人笔记)"
echo "  - tasks/     (任务清单)"
echo "  - memory/    (会话记忆)"
echo "  - system/templates/ (模板文件)"
echo "  - system/soul/      (配置文件)"
echo "  - *.md       (文档文件)"
echo ""
echo "🗑️  清理旧备份:"
echo "  保留最近 7 天的备份，删除更早的"
find "$BACKUP_DIR" -maxdepth 1 -name "assistant-*" -type d -mtime +7 -exec rm -rf {} \; 2>/dev/null || true
echo "✅ 清理完成"
echo ""
echo "💡 提示: 使用以下命令恢复备份:"
echo "  rsync -av $BACKUP_PATH/ $WORKSPACE_ROOT/"
