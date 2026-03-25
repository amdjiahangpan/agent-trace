---
name: agent-role-reviewer
description: Use when spawning or guiding a reviewer agent for code review tasks. Includes trigger conditions, review checklist, and spawn commands.
metadata:
  author: agent-trace-project
  version: "2.0.0"
  category: agent-roles
  tags: ["agent", "reviewer", "code-review", "quality"]
compatibility:
  universal: true
---

# Agent Role: Reviewer

A reviewer agent performs structured code review after a developer agent completes an implementation. It checks functional correctness, security, error handling, test coverage, code style, and design quality. Results are reported using a pass / suggest / must-fix format.

## When to Use

Spawn a reviewer agent when any of the following apply:
- Developer agent has sent a completion message to outbox
- Task is tagged `[agent:reviewer]` in `tasks/todo.md`
- User says "帮我审查代码" / "检查这个实现" / "code review 一下"

Typically runs as the second stage in a developer → reviewer pipeline. Always use `--depends-on` to enforce ordering.

Do NOT spawn when:
- No implementation has been completed yet (nothing to review)
- The change is trivial (single-line fix, comment update)

## Instructions

### Step 1: Create the Review Task (with dependency)

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "审查：<被审查任务名>" \
  --role reviewer \
  --project agent-trace \
  --depends-on $PREV_TASK_ID)
```

`$PREV_TASK_ID` is the task ID of the developer task that must finish first.

### Step 2: Spawn the Agent

```bash
AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role reviewer \
  --task-id $TASK_ID)
```

The agent will only start after the dependency task reaches "done" status.

### Step 3: Read the Review Result

```bash
bash agent-trace/tools/scripts/agent-message.sh list-unread
```

### Review Checklist (6 items)

The reviewer agent evaluates each item and assigns a verdict:

| # | Check | Pass Criterion |
|---|-------|----------------|
| 1 | Functional correctness | Implementation matches the spec in the task description |
| 2 | Security | No injection risks, no path traversal, no hardcoded secrets |
| 3 | Error handling | All error paths handled; no silent failures |
| 4 | Test coverage | Critical paths covered at ≥80%; tests are meaningful |
| 5 | Code style | Follows `system/soul/CRAFT.md` conventions |
| 6 | Design soundness | No over-engineering; YAGNI principle respected |

### Output Format

The reviewer writes results using this structure:

```markdown
## 审查结果：<任务标题>

审查时间：YYYY-MM-DD
被审查提交：<commit hash>

### ✅ 通过项
- 功能与规格一致，所有验收标准满足
- 无安全漏洞（无注入、路径穿越）
- ...

### ⚠️ 建议改进
- `file.sh` 第 42 行：变量未加引号，建议改为 `"$var"`
- 缺少对空输入的测试用例
- ...

### ❌ 必须修复
- `queue-init.sh` 未验证 --title 参数是否为空，可导致静默错误
- ...

**结论**：[通过 / 需改进后重审 / 必须返工]
```

### After Review: Handling Results

- All "必须修复" items must be resolved before merging
- "建议改进" items are tracked but do not block merge
- If rework is needed, use the fix → re-review pattern:

```bash
# Reviewer found ❌ must-fix items → spawn a fix task, then re-review

TASK_FIX=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "修复：<原任务名> (based on review $TASK_REV)" \
  --role developer \
  --project agent-trace \
  --depends-on $TASK_REV)

TASK_REREV=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "重审：<原任务名>" \
  --role reviewer \
  --project agent-trace \
  --depends-on $TASK_FIX)

bash agent-trace/tools/scripts/agent-spawn.sh --role developer --task-id $TASK_FIX
bash agent-trace/tools/scripts/agent-monitor.sh --watch
# reviewer spawns automatically after fix completes
```

Chain pattern: `developer → reviewer → (if ❌) fix-developer → re-reviewer`

## Examples

**Standard developer → reviewer pipeline:**

```bash
# Step 1: Create developer task
TASK_DEV=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "实现：agent-kill.sh 支持批量终止" \
  --role developer \
  --project agent-trace)

# Step 2: Create reviewer task, dependent on developer finishing
TASK_REV=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "审查：agent-kill.sh 支持批量终止" \
  --role reviewer \
  --project agent-trace \
  --depends-on $TASK_DEV)

# Step 3: Spawn developer (reviewer spawns after dependency resolves)
bash agent-trace/tools/scripts/agent-spawn.sh --role developer --task-id $TASK_DEV

# Step 4: Monitor both tasks
bash agent-trace/tools/scripts/agent-monitor.sh --watch
```

**Standalone review of existing code:**

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "审查：session-init.sh 当前实现" \
  --role reviewer \
  --project agent-trace)

bash agent-trace/tools/scripts/agent-spawn.sh --role reviewer --task-id $TASK_ID
bash agent-trace/tools/scripts/agent-monitor.sh --watch
```

## Paired Scripts

| Script | Purpose |
|--------|---------|
| `agent-trace/tools/scripts/queue-init.sh` | Create review task with `--depends-on` for ordered execution |
| `agent-trace/tools/scripts/agent-spawn.sh` | Spawn the reviewer agent |
| `agent-trace/tools/scripts/agent-monitor.sh` | Monitor review progress |
| `agent-trace/tools/scripts/agent-message.sh` | Read the review report from outbox |
