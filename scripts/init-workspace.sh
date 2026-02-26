#!/usr/bin/env bash
set -euo pipefail

# Personal Assistant Workspace - Initialization Script
# 初始化工作区目录结构
# Usage: ./scripts/init-workspace.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(dirname "$SCRIPT_DIR")"

echo "🚀 Personal Assistant Workspace - 初始化"
echo "工作区路径: $WORKSPACE_ROOT"
echo ""

# 切换到工作区根目录
cd "$WORKSPACE_ROOT"

# 创建核心目录
echo "📁 创建目录结构..."

# Projects directory
if [ ! -d "projects" ]; then
    mkdir -p projects
    echo "✅ 创建 projects/ - 项目管理文档"
else
    echo "✓ projects/ 已存在"
fi

# Notes directories
if [ ! -d "notes/daily" ]; then
    mkdir -p notes/daily
    echo "✅ 创建 notes/daily/ - 每日笔记"
else
    echo "✓ notes/daily/ 已存在"
fi

if [ ! -d "notes/learning" ]; then
    mkdir -p notes/learning
    echo "✅ 创建 notes/learning/ - 学习笔记"
else
    echo "✓ notes/learning/ 已存在"
fi

if [ ! -d "notes/meetings" ]; then
    mkdir -p notes/meetings
    echo "✅ 创建 notes/meetings/ - 会议记录"
else
    echo "✓ notes/meetings/ 已存在"
fi

if [ ! -d "notes/ideas" ]; then
    mkdir -p notes/ideas
    echo "✅ 创建 notes/ideas/ - 想法收集"
else
    echo "✓ notes/ideas/ 已存在"
fi

# Tasks directory (从模板初始化)
if [ ! -d "tasks" ]; then
    if [ -d "system/templates/tasks-init" ]; then
        mkdir -p tasks
        cp system/templates/tasks-init/*.md tasks/
        echo "✅ 创建 tasks/ - 任务追踪（已从模板初始化）"
    else
        echo "⚠️  警告: system/templates/tasks-init/ 不存在，无法初始化 tasks/"
        mkdir -p tasks
        echo "✅ 创建 tasks/ - 任务追踪（空目录）"
    fi
else
    echo "✓ tasks/ 已存在"
fi

# Memory directory
if [ ! -d "memory" ]; then
    mkdir -p memory
    echo "✅ 创建 memory/ - 会话记忆"
else
    echo "✓ memory/ 已存在"
fi

# 验证模板目录
echo ""
echo "🔍 验证依赖..."
if [ -d "system/templates" ]; then
    echo "✓ templates/ 目录存在"
else
    echo "⚠️  警告: templates/ 目录不存在"
fi

if [ -d "system/soul" ]; then
    echo "✓ soul/ 目录存在"
else
    echo "⚠️  警告: soul/ 目录不存在"
fi

echo ""
echo "✅ 工作区初始化完成！"
echo ""
echo "目录结构："
echo "  - projects/    项目管理文档"
echo "  - notes/       笔记管理"
echo "  - tasks/       任务追踪"
echo "  - memory/      会话记忆"
echo "  - system/templates/ 可复用模板"
echo "  - system/soul/       模块化上下文"
echo ""
echo "🎯 下一步："
echo "  1. 启动 Claude Code: claude"
echo "  2. 说 '初始化' 让 Claude 读取配置"
echo "  3. 开始使用！"
