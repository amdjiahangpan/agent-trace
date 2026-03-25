---
name: task-management
description: Use when managing tasks in agent-trace — adding todos, marking done, checking agent-tagged tasks, or deciding whether to spawn a subagent. Knows the todo.md syntax and task.sh CLI.
metadata:
  author: agent-trace-project
  version: "2.0.0"
  category: workflow
  tags: ["tasks", "todo", "agent", "cli"]
compatibility:
  universal: true
---

# Task Management

Manages tasks in `tasks/todo.md` using the `task.sh` CLI or direct file editing. Supports `[agent:*]` tag syntax to mark tasks for subagent execution, and provides logic for deciding when to spawn agents.

## When to Use

Trigger this skill when:
- User says "添加任务" / "记一下" / "帮我加个 todo"
- User says "标记完成" / "任务完成了" / "done"
- User says "查看待办" / "有什么任务" / "今天要做什么"
- Detected `[agent:*]` tags in `tasks/todo.md` and deciding whether to spawn
- User says "需要 Agent 帮我做这个"

## Core Concepts

### todo.md Syntax

```markdown
## Todo

- [ ] 普通任务描述
- [ ] 需要 Developer Agent 的任务 [agent:developer]
- [ ] 需要 Reviewer Agent 的任务 [agent:reviewer]
- [ ] 需要 Researcher Agent 的任务 [agent:researcher]
- [x] 已完成的任务
```

**`[agent:*]` tags:**
- `[agent:developer]` — implementation tasks (write code, create scripts, build features)
- `[agent:reviewer]` — review tasks (code review, quality check)
- `[agent:researcher]` — research tasks (investigate tools, compare options, produce reports)

### When to Spawn an Agent

Spawn a subagent when ALL of:
- Task estimated >30 minutes
- Task is self-contained (doesn't need real-time decisions)
- Task has a specialized role (`[agent:developer/reviewer/researcher]`)

Don't spawn when:
- Task <30 minutes
- Task needs frequent user confirmation
- Task has strong dependencies on other in-progress work

## Instructions

### Adding Tasks

**Single task (use CLI):**
```bash
bash agent-trace/tools/scripts/task.sh add "任务描述"
# With agent tag:
bash agent-trace/tools/scripts/task.sh add "实现登录功能" --agent developer
```

**Multiple tasks (edit directly):**
Open `tasks/todo.md` and append under `## Todo`.

### Viewing Tasks

```bash
bash agent-trace/tools/scripts/task.sh list
```

Or read `tasks/todo.md` directly.

### Completing Tasks

```bash
bash agent-trace/tools/scripts/task.sh done <task-number>
```

### Checking Agent Suggestions

```bash
# Get spawn suggestions for [agent:*] tagged tasks
bash agent-trace/tools/scripts/task.sh suggest-agents

# Scan [agent:*] tags and output ready-to-run commands
bash agent-trace/tools/scripts/auto-agent.sh
```

### Spawning an Agent

When a task qualifies for agent execution:

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "任务标题" \
  --role developer|reviewer|researcher \
  --project agent-trace)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role developer|reviewer|researcher \
  --task-id $TASK_ID)

# Monitor
bash agent-trace/tools/scripts/agent-monitor.sh --watch
```

## Examples

### Add a Normal Task

```
User: "帮我记一下，下午要整理 session-initialization skill"

→ bash agent-trace/tools/scripts/task.sh add "整理 session-initialization skill"
→ Confirm: "已添加到待办 ✅"
```

### Add a Task for Developer Agent

```
User: "帮我把用户登录功能交给 Agent 实现"

→ bash agent-trace/tools/scripts/task.sh add "实现用户登录功能" --agent developer
→ Confirm: "已添加，标记 [agent:developer]。运行 suggest-agents 查看启动命令。"
```

### View and Mark Done

```
User: "待办有什么？"
→ bash agent-trace/tools/scripts/task.sh list
→ Display task list

User: "第 2 个完成了"
→ bash agent-trace/tools/scripts/task.sh done 2
→ Confirm: "任务 #2 已标记完成 ✅"
```

### Check Agent Tasks

```
User: "有哪些任务可以交给 Agent？"
→ bash agent-trace/tools/scripts/task.sh suggest-agents
→ Output: spawn commands for each [agent:*] tagged task
```

## Paired Script

| Layer | File | Role |
|-------|------|------|
| Script | `tools/scripts/task.sh` | CLI for add/list/done/suggest-agents |
| Script | `tools/scripts/auto-agent.sh` | Scans `[agent:*]` tags, outputs spawn commands |
| Script | `tools/scripts/queue-init.sh` | Registers task in agent queue |
| Script | `tools/scripts/agent-spawn.sh` | Starts a tmux agent for a queued task |
| **Skill** | `tools/skills/task-management/skill/SKILL.md` | **Defines syntax, CLI commands, and spawn decision logic** |
