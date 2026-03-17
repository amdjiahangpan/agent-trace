---
name: task-management
description: Use when managing tasks in agent-trace — adding todos, marking done, checking agent-tagged tasks, or deciding whether to spawn a subagent. Knows the todo.md syntax and task.sh CLI.
metadata:
  author: agent-trace-project
  version: "1.0.0"
  category: workflow
  tags: ["tasks", "todo", "agent", "management"]
compatibility:
  universal: true
---

# skill: task-management

## 触发条件

- 用户说「添加任务」「标记完成」「查看待办」
- 用户描述一个需要执行的工作项
- 检测到 todo.md 中有 `[agent:*]` 标记时建议启动

## todo.md 语法

```markdown
- [ ] 普通任务描述
- [x] 已完成任务
- [ ] [agent:developer] 需要 developer agent 执行的任务
- [ ] [agent:reviewer] 代码审查任务
- [ ] [agent:researcher] 调研任务
```

## task.sh 使用指南

```bash
# 添加普通任务
bash agent-trace/tools/scripts/task.sh add "任务描述"

# 添加 agent 任务
bash agent-trace/tools/scripts/task.sh add "任务描述" --agent developer

# 查看所有待办
bash agent-trace/tools/scripts/task.sh list

# 只看 agent 任务
bash agent-trace/tools/scripts/task.sh list --agent

# 标记第 N 项完成
bash agent-trace/tools/scripts/task.sh done <N>

# 查看 agent 启动建议
bash agent-trace/tools/scripts/task.sh suggest-agents
```

## 决策规则：何时用 task.sh vs 直接编辑 todo.md

| 场景 | 推荐操作 |
|------|---------|
| 添加单个任务 | `task.sh add` |
| 批量整理/重排序 | 直接编辑 todo.md |
| 标记完成 | `task.sh done <N>` |
| 查看任务状态 | `task.sh list` |
| 决定是否启动 agent | `task.sh suggest-agents` |

## 启动 agent 的判断条件

**自动建议启动**（满足任一）：
- 任务预估 > 30 分钟
- 任务可并行执行（无需用户实时确认）
- 任务需要专门角色（代码实现/审查/调研）

**不建议启动**：
- 30 分钟内可完成
- 需要逐步确认
- 强依赖当前上下文
