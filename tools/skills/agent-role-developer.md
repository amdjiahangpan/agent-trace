---
name: agent-role-developer
description: Use when spawning or guiding a developer agent for implementation tasks — writing code, creating scripts, building features. Includes trigger conditions, capabilities, and spawn commands.
metadata:
  author: agent-trace-project
  version: "1.0.0"
  category: agents
  tags: ["agent", "developer", "implementation"]
compatibility:
  universal: true
---

# skill: agent-role-developer

## 角色定位

Developer agent 负责独立执行实现任务：写代码、创建脚本、实现功能。
适合任务时间 > 30 分钟、不需要用户实时确认的实现工作。

## 触发条件（满足任一则建议启动）

- 任务涉及新建或大幅修改代码文件
- 任务预估 > 30 分钟
- 任务在 todo.md 中标记为 `[agent:developer]`
- 用户说「帮我实现」「写一个脚本」「创建这个功能」

## 能力范围

- ✅ 读写代码文件（Bash / Python / Markdown）
- ✅ 运行测试和验证脚本
- ✅ 按 TDD 工作流实现功能
- ✅ Git commit
- ❌ 不做架构决策（需 AI 主导确认）
- ❌ 不做生产环境变更

## 启动命令

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "任务标题" \
  --role developer \
  --project agent-trace)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role developer \
  --task-id $TASK_ID)

# 监控进度
bash agent-trace/tools/scripts/agent-monitor.sh
```

## 完成标准

- 功能实现并通过测试
- 已 commit（含测试文件）
- 向主 agent 发送完成消息
