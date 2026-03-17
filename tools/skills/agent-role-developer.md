---
name: agent-role-developer
description: Use when spawning or guiding a developer agent for implementation tasks — writing code, creating scripts, building features. Includes trigger conditions, capabilities, and spawn commands.
metadata:
  author: agent-trace-project
  version: "2.0.0"
  category: agent-roles
  tags: ["agent", "developer", "implementation", "tdd"]
compatibility:
  universal: true
---

# Agent Role: Developer

A developer agent executes implementation tasks autonomously: writing code, creating scripts, and building features using a TDD workflow. Suitable for tasks exceeding 30 minutes that do not require real-time user confirmation.

## When to Use

Spawn a developer agent when any of the following apply:
- Task involves creating new files or significantly modifying existing code
- Estimated effort exceeds 30 minutes
- Task is tagged `[agent:developer]` in `tasks/todo.md`
- User says "帮我实现" / "写一个脚本" / "创建这个功能" / "实现 XXX"

Do NOT spawn when:
- Task requires real-time decisions or user confirmation at each step
- Task is under 30 minutes (complete directly instead)
- Task is purely research or documentation (use researcher role)

## Instructions

### Step 1: Create the Task

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "实现：<任务标题>" \
  --role developer \
  --project agent-trace)
```

Include in the task description:
- Acceptance criteria (what done looks like)
- Files to create or modify
- Any constraints or dependencies

### Step 2: Spawn the Agent

```bash
AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role developer \
  --task-id $TASK_ID)
```

Add `--worktree` flag if the task should be isolated in a git worktree:
```bash
AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role developer \
  --task-id $TASK_ID \
  --worktree)
```

### Step 3: Monitor Progress

```bash
# Watch mode (refreshes automatically)
bash agent-trace/tools/scripts/agent-monitor.sh --watch

# Single status check
bash agent-trace/tools/scripts/agent-monitor.sh
```

### Agent Execution Workflow (what the agent does)

1. Read task from inbox (`system/agents/queue/<task-id>/`)
2. Plan implementation (identify files, dependencies, test approach)
3. Write failing tests first (RED phase)
4. Implement minimal code to pass tests (GREEN phase)
5. Refactor for clarity (IMPROVE phase)
6. Verify all tests pass and coverage is acceptable
7. Git commit with descriptive message
8. Write completion message to outbox

### Capabilities

| Capability | Available |
|-----------|-----------|
| Read/write code files | Yes |
| Run tests and validation scripts | Yes |
| TDD workflow (RED/GREEN/IMPROVE) | Yes |
| Git commit | Yes |
| Architectural decisions | No — escalate to orchestrator |
| Production environment changes | No |
| Real-time user confirmation loops | No |

### Completion Criteria

The agent reports done when all of the following are true:
- Feature implemented and all tests pass
- Commit created (including test files)
- Completion message written to outbox for orchestrator to read

## Examples

**Basic feature implementation:**

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "实现：sync-skills.sh 支持 --dry-run 参数" \
  --role developer \
  --project agent-trace)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role developer \
  --task-id $TASK_ID)

bash agent-trace/tools/scripts/agent-monitor.sh --watch
```

**Implementation followed by review (chained tasks):**

```bash
# Create both tasks upfront; reviewer depends on developer finishing
TASK_DEV=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "实现：queue-init.sh 优先级排序" \
  --role developer \
  --project agent-trace)

TASK_REV=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "审查：queue-init.sh 优先级排序" \
  --role reviewer \
  --project agent-trace \
  --depends-on $TASK_DEV)

bash agent-trace/tools/scripts/agent-spawn.sh --role developer --task-id $TASK_DEV
bash agent-trace/tools/scripts/agent-monitor.sh --watch
# Reviewer agent spawns automatically once dependency is satisfied
```

## Paired Scripts

| Script | Purpose |
|--------|---------|
| `agent-trace/tools/scripts/queue-init.sh` | Create and enqueue the implementation task |
| `agent-trace/tools/scripts/agent-spawn.sh` | Spawn the developer agent for the task |
| `agent-trace/tools/scripts/agent-monitor.sh` | Monitor agent progress (use `--watch` for live view) |
| `agent-trace/tools/scripts/agent-message.sh` | Read completion messages from outbox |
| `agent-trace/tools/scripts/agent-kill.sh` | Terminate agent if needed |
