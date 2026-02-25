#!/usr/bin/env bash
set -euo pipefail

# Personal Assistant Workspace - New Project Script
# 创建新项目管理文档
# Usage: ./scripts/new-project.sh PROJECT_NAME [CODE_PATH]

PROJECT_NAME="${1:-}"
CODE_PATH="${2:-}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

# Function to show usage
usage() {
  echo "Usage: $0 PROJECT_NAME [CODE_PATH]"
  echo ""
  echo "创建新项目管理文档"
  echo ""
  echo "Arguments:"
  echo "  PROJECT_NAME  项目名称（小写+连字符，如 my-blog）"
  echo "  CODE_PATH     代码仓库路径（可选，示例：\$WORKSPACE_ROOT/my-blog）"
  echo ""
  echo "Examples:"
  echo "  $0 user-auth"
  echo "  $0 my-blog \$WORKSPACE_ROOT/my-blog"
  echo "  $0 api-server /mnt/c/projects/api-server"
  exit 1
}

# Validate PROJECT_NAME is provided
if [[ -z "$PROJECT_NAME" ]]; then
  echo "错误: 缺少 PROJECT_NAME 参数"
  usage
fi

# Validate PROJECT_NAME format (lowercase with hyphens)
if ! [[ "$PROJECT_NAME" =~ ^[a-z0-9-]+$ ]]; then
  echo "错误: PROJECT_NAME 必须是小写字母、数字和连字符（如 my-project）"
  exit 1
fi

PROJECT_DIR="$WORKSPACE_ROOT/projects/$PROJECT_NAME"

# Check if project already exists
if [ -d "$PROJECT_DIR" ]; then
  echo "错误: 项目 '$PROJECT_NAME' 已存在: $PROJECT_DIR"
  exit 1
fi

echo "📦 创建新项目: $PROJECT_NAME"
echo "项目目录: $PROJECT_DIR"
echo ""

# Create project directory
mkdir -p "$PROJECT_DIR"

# Create plan.md
cat > "$PROJECT_DIR/plan.md" << EOF
# $PROJECT_NAME - 项目规划

> 创建日期: $(date +%Y-%m-%d)

---

## 项目概述

**项目名称**: $PROJECT_NAME

**代码位置**: ${CODE_PATH:-待定}

**项目描述**: [在这里描述项目的目的和功能]

---

## 技术栈

- **语言**:
- **框架**:
- **数据库**:
- **其他**:

---

## 功能清单

### 核心功能

- [ ] 功能 1
- [ ] 功能 2
- [ ] 功能 3

### 扩展功能

- [ ] 扩展功能 1
- [ ] 扩展功能 2

---

## 架构设计

[在这里描述系统架构、模块划分等]

---

## 时间规划

- **开始日期**: $(date +%Y-%m-%d)
- **预计完成**:
- **里程碑**:
  - [ ] Milestone 1
  - [ ] Milestone 2

---

## 相关资源

- **文档**:
- **设计稿**:
- **API 文档**:
EOF

# Create tasks.md
cat > "$PROJECT_DIR/tasks.md" << EOF
# $PROJECT_NAME - 任务清单

> 项目任务追踪

---

## 待办任务

### 高优先级

- [ ] 任务 1

### 中优先级

### 低优先级

---

## 进行中

---

## 已完成

---

**提示**: 使用 \`- [ ]\` 表示待办，\`- [x]\` 表示已完成
EOF

# Create decisions.md
cat > "$PROJECT_DIR/decisions.md" << EOF
# $PROJECT_NAME - 技术决策

> 记录重要的技术决策和原因

---

## 决策记录

### [$(date +%Y-%m-%d)] 初始化项目

**背景**: 开始新项目

**决策**:
- 选择技术栈
- 确定架构模式

**原因**:

**影响**:

---

**提示**: 每次重要技术决策都应记录在这里，包括背景、决策内容、原因和影响
EOF

# Create progress.md
cat > "$PROJECT_DIR/progress.md" << EOF
# $PROJECT_NAME - 进度追踪

> 项目开发进度记录

---

## 当前状态

**状态**: 🟡 规划中
**进度**: 0%
**更新日期**: $(date +%Y-%m-%d)

---

## 进度历史

### $(date +%Y-%m-%d)

- ✅ 创建项目管理文档
- 📝 待定义项目范围和目标

---

**提示**: 定期更新进度，记录完成的工作和遇到的问题
EOF

# Create README.md
cat > "$PROJECT_DIR/README.md" << EOF
# $PROJECT_NAME

> 项目管理文档

---

## 📂 文件说明

| 文件 | 用途 |
|------|------|
| [plan.md](./plan.md) | 项目规划、功能清单、架构设计 |
| [tasks.md](./tasks.md) | 任务清单和进度追踪 |
| [decisions.md](./decisions.md) | 技术决策记录 |
| [progress.md](./progress.md) | 开发进度和更新历史 |

---

## 🎯 快速开始

1. 查看 [plan.md](./plan.md) 了解项目规划
2. 查看 [tasks.md](./tasks.md) 了解当前任务
3. 开始开发！

---

## 💻 代码位置

${CODE_PATH:+**代码仓库**: $CODE_PATH}
${CODE_PATH:-**代码仓库**: 待定}

---

**创建日期**: $(date +%Y-%m-%d)
EOF

echo "✅ 项目创建完成！"
echo ""
echo "📁 创建的文件："
echo "  - $PROJECT_DIR/README.md"
echo "  - $PROJECT_DIR/plan.md"
echo "  - $PROJECT_DIR/tasks.md"
echo "  - $PROJECT_DIR/decisions.md"
echo "  - $PROJECT_DIR/progress.md"
echo ""
echo "🎯 下一步："
echo "  1. 编辑 plan.md 完善项目规划"
echo "  2. 在 tasks.md 中添加具体任务"
echo "  3. 开始开发！"
${CODE_PATH:+echo "  4. 代码在: $CODE_PATH"}
