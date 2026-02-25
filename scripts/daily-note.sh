#!/usr/bin/env bash
set -euo pipefail

# Personal Assistant Workspace - Daily Note Script
# 创建今日笔记
# Usage: ./scripts/daily-note.sh [DATE]

DATE="${1:-$(date +%Y-%m-%d)}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

DAILY_DIR="$WORKSPACE_ROOT/notes/daily"
DAILY_FILE="$DAILY_DIR/$DATE.md"

echo "📝 创建每日笔记: $DATE"
echo ""

# 确保目录存在
mkdir -p "$DAILY_DIR"

# 检查文件是否已存在
if [ -f "$DAILY_FILE" ]; then
  echo "✓ 笔记已存在: $DAILY_FILE"
  echo ""
  echo "💡 使用以下命令打开:"
  echo "  code $DAILY_FILE"
  echo "  vim $DAILY_FILE"
  exit 0
fi

# 创建笔记文件
cat > "$DAILY_FILE" << EOF
# 每日笔记 - $DATE

> 记录今天的工作和想法

---

## 📋 今日计划

- [ ]
- [ ]
- [ ]

---

## 💡 工作记录

### 上午



### 下午



---

## 🎯 完成的任务

-

---

## 💭 想法和灵感



---

## 📚 学习收获



---

## 🔗 相关链接

-

---

**创建时间**: $(date +%H:%M:%S)
EOF

echo "✅ 笔记创建完成！"
echo ""
echo "📁 文件位置: $DAILY_FILE"
echo ""
echo "💡 下一步:"
echo "  1. 使用编辑器打开: code $DAILY_FILE"
echo "  2. 填写今日计划"
echo "  3. 记录工作内容"
