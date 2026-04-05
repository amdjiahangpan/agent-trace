---
name: task-management
description: Use when managing tasks in agent-trace — adding todo items, marking items done, or checking current tasks in tasks/todo.md.
metadata:
  author: agent-trace-project
  version: "3.0.0"
  category: workflow
  tags: ["tasks", "todo", "workflow"]
compatibility:
  universal: true
---

# Task Management

Manage work items in `tasks/todo.md` and related task files.

## When to Use

Trigger this skill when:
- User says "添加任务" / "记一下" / "帮我加个 todo"
- User says "标记完成" / "done" / "这个做完了"
- User says "查看待办" / "今天要做什么" / "现在还有哪些任务"
- You need to move work between `todo.md` / `in-progress.md` / `done.md`

## Core Principles

- `tasks/todo.md` 是当前待办入口
- `tasks/in-progress.md` 记录跨会话仍在推进的事项
- `tasks/done.md` 记录已经完成的事项
- 优先保持内容简洁，不把任务文件写成项目设计文档

## Instructions

### 查看任务

优先读取：
- `tasks/todo.md`
- 需要时再看 `tasks/in-progress.md` 或 `tasks/done.md`

### 添加任务

- 单条任务可直接用 `task.sh` 添加
- 多条任务或需要重排时，直接编辑任务文件
- 任务描述尽量短，写成可执行动作

示例：

```bash
bash agent-trace/tools/scripts/task.sh add "整理 session-initialization skill"
```

### 标记完成

可用 `task.sh` 标记完成，或直接编辑任务文件，把已完成事项归档到 `done.md`。

示例：

```bash
bash agent-trace/tools/scripts/task.sh done <task-number>
```

### 调整任务状态

常见整理方式：

- 近期要做的内容保留在 `todo.md`
- 做到一半、下次还要继续的内容移到 `in-progress.md`
- 已完成事项移到 `done.md`
- 暂不执行但值得保留的想法放到 `backlog.md`

## Examples

### 添加待办

```text
用户：帮我记一下，后面要检查 session-init 的输出

→ 添加到 tasks/todo.md
```

### 查看当前任务

```text
用户：现在还有哪些任务？

→ 读取 tasks/todo.md，必要时补充 in-progress.md
```

### 归档完成事项

```text
用户：这个任务做完了

→ 从 todo.md 移出，并归档到 done.md
```

## Paired Script

| Layer | File | Role |
|-------|------|------|
| Script | `tools/scripts/task.sh` | 维护 todo 列表的简单 CLI |
| **Skill** | `tools/skills/task-management/skill/SKILL.md` | 定义何时查看、添加、整理任务 |
